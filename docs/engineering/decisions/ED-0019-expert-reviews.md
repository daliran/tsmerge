# ED-0019 — In-depth reviews by a panel of independent expert agents

- **Status:** accepted
- **Date:** 2026-11-01
- **Decided by:** the author
- **Changes:** 2026-11-18: the review covers the whole repository by default, with three docs roles; every item gets options and a recommendation; a fixer fixes mechanical slips and turns the rest into open questions, so a review leads straight to answerable questions instead of a report to transcribe by hand

## Problem

- A setup like this one (scripts, cluster rules, reproducibility, docs) has failure paths that a single reading misses.
- A review by one AI (artificial intelligence) agent anchors on its own first reading; several agents that see each other's work converge on the same opinions.
- AI reviewers can be confidently wrong: findings must be checked against the files, not trusted.
- Agreement between AI reviewers is not evidence: they make correlated errors (research on multi-judge panels shows several AI judges are worth far fewer independent votes than their number).

## Options

### A — a panel of independent expert roles, then mechanical checks, then one verifying aggregator

- Find (independently, in parallel) → check (scripts) → verify (one aggregator) → report.

### B — a single reviewing agent

- Cheaper, but one viewpoint, and nothing checks its claims.

### C — the built-in `/code-review`

- Reviews a diff for correctness bugs; not role-based, not aware of the project's rules, no saved report. Complementary, not a replacement.

## Decision

Option A, as the `/expert-review` skill ([.claude/README.md](../../../.claude/README.md)):

- **the whole repository by default,** code and docs; a path narrows it;
- **roles are experts**, not stakeholders: `python-expert`, `ml-engineer`, `hpc-engineer`, `reproducibility`, `researcher`, and for the docs `accuracy`, `coherence`, `reader`; later `methodology`, `timeseries`, `merging`, when their material exists;
- each reviewer works independently and must cite `path:line` with a quoted line;
- scripts check every citation and the repository's hygiene (personal data, secrets, links, ids, US English);
- every finding gives the options to fix it, with their consequences, and a recommendation;
- one aggregator verifies every finding against the files, merges duplicates, ranks by verified impact, never by how many roles raised a point, and gives each item a handling: fix, question or report;
- **one fixer** then fixes only what can't change meaning (typos, broken links, stale indexes and counts, formatting; in code, only typos in comments and docstrings), and turns every other item into an open question (`EQ-`, `RQ-`) with its options and recommendation; it never changes what code does, a decision or the agent instructions, and never commits;
- the report goes to `outputs/expert-reviews/` (git-ignored);
- **launched manually only** (`/expert-review`): it starts about 10 agents;
- **never the cluster:** checks that need the cluster are listed as proposed checks, for the user to approve ([ED-0011](ED-0011-expert-review-guard.md));
- it may ask the user high-level questions while it runs (scope, focus, an unclear handling); decisions on the findings wait for the open questions;
- the user then answers the questions one at a time, and each answer becomes a decision or a change to the docs ([ED-0016](ED-0016-engineering-docs.md)).

## Consequences

- The first review (2026-11-01) produced 51 verified items; every decision that solves one says so ("raised by the first expert review"), and the rest became open questions.
- A review costs several agents' worth of tokens: worth it before relying on a setup, after many changes, or for a new area.
- The fixer's changes land in the working tree, uncommitted, next to the user's own: the skill warns first, and the user reviews them with `git diff`.

## Revisit if

- reviews keep producing mostly dropped or low-value findings (then: fewer roles, or narrower scopes);
- the experiment code exists (then: activate the later roles).
