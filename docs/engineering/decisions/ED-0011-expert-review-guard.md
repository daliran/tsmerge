# ED-0011 — A guard hook keeps the skills' agents off the cluster and within their files

- **Status:** accepted
- **Date:** 2026-11-01
- **Decided by:** the author
- **Changes:** 2026-11-18: the guard covers every skill's agents, each with its own write rule: the review's new fixer ([ED-0019](ED-0019-expert-reviews.md)) and the docs consolidation's agents ([ED-0038](ED-0038-docs-consolidation.md))

## Problem

The repository's skills ([.claude/README.md](../../../.claude/README.md)) run several AI (artificial intelligence) agents: the expert review's reviewers, aggregator and fixer, and the docs consolidation's agents.

They must never contact the cluster, and each must write only what its job needs: the reviewers their review folder, the fixer and the consolidation's agents the docs, never the agent instructions or secrets.

In the first review (2026-11-01):

- the guard hook, declared inside the review agents' own definitions, **never ran**: commands it should have blocked went through (only the agents' instructions kept them off the cluster);
- its matching was too strict (it blocked `grep ssh …`) and too loose (it missed `cd scripts && cluster/submit.sh`), and it failed open on unreadable input;
- the harness refuses report files written by subagents, so the aggregator couldn't save its report.

## Options

### A — a project hook, filtered by agent

- Registered in `.claude/settings.json`, where hooks reliably run; acts only when the caller is one of the skills' agents.
- The hook runs on every tool call of every session, so it must be fast and silent for everyone else.

### B — keep the hook in the agents' definitions

- No effect on other sessions, but it silently didn't run, with no way to confirm it's active.

### C — no hook

- Only the agents' instructions protect the cluster: no safety net.

## Decision

Option A ([agent_guard.py](../../../.claude/hooks/agent_guard.py)):

- registered in `.claude/settings.json`, run with the project environment's Python (uv's 3.12.16, the fastest launcher); for any caller other than the skills' agents (`WRITE_RULES` in the hook), it allows everything;
- it checks **what each part of a command runs**, not every word:
  - it blocks `ssh`, `rsync`, `scp`, Slurm commands, any cluster script, and the scripts that write outside the review folder (`run_local.sh`, `render_diagrams.sh`), under any path;
  - it allows reading and checking them (`grep`, `cat`, `shellcheck`, `bash -n`);
- it blocks Write/Edit calls outside what each agent may write:
  - the review's reviewers and aggregator: `outputs/expert-reviews/` only;
  - the review's fixer: the repository, except the decision files and `outputs/` other than its review folder;
  - the consolidation's agents: `docs/`, every `README.md` outside `.claude/` (tooling, owned by the user), `CONTRIBUTING.md` and `outputs/docs-consolidations/`; its checker only that folder;
  - for every agent, never `CLAUDE.md`, `CLAUDE.local.md`, `.env`, `uv.lock`, git's files, or the guardrails themselves (`.claude/settings*.json`, `.claude/hooks/`, `.claude/agents/`, `.githooks/`, `scripts/check.sh`), so no agent can weaken its own limits or the checks;
  - what an agent may change inside what it can write (typos, links, wording) is set by its instructions;
- it fails closed: unreadable input is blocked;
- every call it checks is logged to `outputs/agent-guard.log` (git-ignored): an audit trail, and proof it runs;
- the aggregator returns the report as text; `save_report.py` writes it unchanged.

**Verified:** by `tests/test_agent_guard.py`; live, a review agent's call appeared in the log (2026-11-01).

## Consequences

- The guard needs the project environment (`uv sync`): without `.venv`, the hook can't start and doesn't block.
- It inspects command text: a guardrail, not a security boundary. The agents' instructions forbid the same things.

## Revisit if

- Claude Code gains a reliable per-agent permission system: replace the hook with it;
- the log shows blocked calls that were legitimate, or allowed calls that weren't.
