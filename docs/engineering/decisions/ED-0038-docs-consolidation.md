# ED-0038 — The docs are consolidated by a skill that takes them as true

- **Status:** accepted
- **Date:** 2026-11-18
- **Decided by:** the author
- **Changes:** 2026-11-19: every run is full, from scratch, with no state file: the author always runs it from scratch, so a record of earlier runs adds a file without saving work

## Problem

- The docs grow by small steps: new knowledge docs, answered questions, decisions updated in place, figures added one at a time.
- Over time they drift: a fact written in several places, a decision that only refines another, a question written against text that has since changed, an index or a reading order that lags behind.
- The expert review ([ED-0019](ED-0019-expert-reviews.md)) finds what is wrong or missing, but it doesn't make the docs compact and easy to read: that is a different job, which takes the docs as correct.

## Options

### A — a consolidation skill with planned, phased agents

- A lead plans the work as tasks; analysts, writers and an editor carry it out; a read-only checker verifies the result against a fixed checklist.
- Major changes only from a plan the user approves; real issues asked during the run.
- Several agents per run, but each works on a disjoint set of files.

### B — consolidate by hand, in the main session

- No extra agents, but one context reading every doc fills up fast, and nothing checks the result independently.

### C — fold consolidation into the expert review

- One skill fewer, but a review that also rewrites mixes finding problems with changing text, and its findings would be about text it just changed.

## Decision

Option A, as the `/docs-consolidate` skill ([.claude/README.md](../../../.claude/README.md)):

- **takes the docs as true:** it changes how they say things and how the knowledge is organized, never what they say; gaps and improvements are left to the expert review;
- **reads the whole repository, writes only `docs/`,** and in the other READMEs and `CONTRIBUTING.md` only references and stale facts; never code, `.claude/` or the agent instructions;
- **literature notes:** links and formatting only, because they are verified distillations of their papers;
- **merges and clears:** folds decisions that only refine another, merges duplicate questions, and clears questions the docs answer once the user confirms; retired ids stay reserved;
- **asks during the run,** one question at a time, with options and a recommendation, only when an agent can't finish without a choice;
- **major changes only from an approved plan;**
- **always from scratch:** every run reads all the docs as they are now and plans from them; nothing is carried over from earlier runs;
- **launched manually only;** the agents are guarded like the review's ([ED-0011](ED-0011-expert-review-guard.md)).

## Consequences

- A run costs about 6 to 10 agents.
- The run's changes land in the working tree, uncommitted: the user reviews them with `git diff` and commits them.
- Mentions in files the skill may not write (code, `.claude/`, `CLAUDE.md`) are reported, not fixed.

## Revisit if

- runs keep producing changes the user reverts (then: a narrower policy);
- the docs stay small enough to keep consistent by hand.
