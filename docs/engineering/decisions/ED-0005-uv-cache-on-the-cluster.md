# ED-0005 — On the cluster, uv's cache is temporary, on the login node's local disk

- **Status:** accepted
- **Date:** 2026-11-01
- **Decided by:** the author

## Problem

The first build of the environment on the Unimore cluster (`setup_remote.sh`) failed twice with `Disk quota exceeded` in the home folder, while uv was unpacking PyTorch.

- **Space was not the cause:** about a quarter of the 100 GB was used.
- **The number of files is the likely cause:**
  - the home held very many files when the build failed (old VS Code server versions, caches, other projects), and the failure always came while *creating* files.
  - `squota` reports usage in "chunks" but shows no limit for them, and the documentation states no file limit.
  - A limit on the number of files is therefore a **hypothesis**, consistent with every observation but not confirmed.

**Why uv creates so many files there.**

- uv keeps every downloaded package **unpacked** in its cache (17,165 small files for this project's environment).
- On the cluster's home file system uv **copies** files from the cache into the environment instead of linking them, so every installed file existed twice: once in the cache, once in the environment.

**When the cache is used.** Only while installing packages: `uv sync` in `setup_remote.sh`, on the login node, once per change of `uv.lock` or of uv. Jobs never use it: they run the environment's Python directly.

**Immediate fix:** `uv cache prune` removed tens of thousands of unused files; the build then succeeded.

## Options

### A — the cache in `/work`

- Fast rebuilds; nothing in the home.
- About 17,000 small files on `/work` (BeeGFS), which the cluster documentation asks to avoid, counting against the project's quota.

### B — a temporary cache on the login node's local disk

- `setup_remote.sh` creates a temporary folder in the login node's `/tmp` (a local disk, 71 GB free), uses it as uv's cache for the build, and deletes it at the end.
- **No files left** on any shared storage.
- Each rebuild downloads the packages again (about 2.5 GB); rebuilds are rare.

### C — the cache in the home (uv's default)

- Fast rebuilds.
- Thousands more files in the home with every package: what caused the failure.

## Decision

Option B.

## Consequences

- The home holds only the environment itself (about 17,600 files now), not a second copy of it.
- A rebuild takes a few minutes longer for the downloads.
- The file-count limit of `/homes` stays a hypothesis: the official documentation describes none. Instead of measuring it, the home is kept lean ([cluster.md](../cluster.md#keeping-the-home-lean)).
- Other things in the cluster home add to the file count and are not managed by this repository (VS Code's server, other projects, other caches): see [cluster.md](../cluster.md#keeping-the-home-lean).

## Revisit if

- a file-count limit on `/homes` is confirmed or ruled out (e.g. by the HPC (high-performance computing) helpdesk), or a build fails again in a lean home;
- rebuilds become frequent enough that downloading 2.5 GB each time hurts.
