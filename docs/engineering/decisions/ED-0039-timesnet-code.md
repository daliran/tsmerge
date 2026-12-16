# ED-0039 — TimesNet's code is copied into `third_party/`, apart from our own

- **Status:** accepted
- **Date:** 2026-12-16
- **Decided by:** the author

## Problem

The second architecture is TimesNet, as the Time-Series-Library released it ([RD-0004](../../research/decisions/RD-0004-second-architecture.md)). The library isn't an installable package, so its code must reach every run some other way, on the cluster as locally.

## Options

### A — copy the files the model needs

- Three files and the license; every run freezes them with the rest of the code.
- Someone else's code enters the repository, under its own license.

### B — import it from a clone outside the repository

- Nothing is copied, but the clone must exist at the right commit on every machine, and a run's frozen code no longer holds everything it executed.

### C — write it again

- Our style and our checks, but no longer the released model: a difference in results could come from our version.

## Decision

Option A, in a folder of its own, [third_party/time_series_library/](../../../third_party/time_series_library/README.md), pinned at commit `4e938a17`:

- the MIT (Massachusetts Institute of Technology) license asks for its notice to be kept, so `LICENSE` comes with the files;
- only the two import lines of the model change, so that Python finds the files where they are;
- ruff skips `third_party/`;
- whatever this work adapts goes in `tsmerge/`, never in the copied files.

## Consequences

- The folder's README lists the files, the source and every difference from it.
- A test builds the model for both tasks and checks the shape of what it returns.
- Other code copied from outside follows the same rules, in its own folder under `third_party/`.

## Revisit if

- the library becomes an installable package;
- an experiment needs a change inside the copied files that can't be made from `tsmerge/`.
