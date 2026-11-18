# .claude

Claude Code configuration for this repository: skills, subagents and hooks. The agents' rules are in the root [CLAUDE.md](../CLAUDE.md).

## Skills

Invoked with `/<name>`.

| Skill | What it does | Invocation |
|---|---|---|
| [commit-plan](skills/commit-plan/SKILL.md) | Checks the uncommitted changes and proposes Conventional Commits, with the git commands for you to run | when you ask for a commit plan |
| [expert-review](skills/expert-review/SKILL.md) | A panel of independent expert reviewers (Python, ML engineering, HPC/Slurm, reproducibility, research, and the docs' accuracy, coherence and readability) reviews the whole repository; an aggregator verifies their findings into one report in `outputs/expert-reviews/`, with options and a recommendation for each item; a fixer fixes the mechanical slips and turns the rest into open questions | manual only: `/expert-review [scope]` |

## Subagents

| Agent | Used by | Why it exists |
|---|---|---|
| [expert-reviewer](agents/expert-reviewer.md) | `expert-review` | one reviewer, with limited tools and the guard hook |
| [expert-review-aggregator](agents/expert-review-aggregator.md) | `expert-review` | verifies and merges the findings and returns the report as text (subagents can't write report files), with the same limits |
| [expert-review-fixer](agents/expert-review-fixer.md) | `expert-review` | fixes the mechanical slips and writes the open questions, with the guard hook keeping it off the cluster and away from the protected files |

## Hooks

| Hook | Runs | What it does |
|---|---|---|
| [expert_review_guard.py](hooks/expert_review_guard.py) | before every shell command and Write/Edit call, registered in [settings.json](settings.json); it acts only when the caller is one of the three subagents above | blocks running a cluster or network program (`ssh`, `rsync`, Slurm) or a cluster script, `run_local.sh` or `render_diagrams.sh` (they write files) under any path; blocks Write/Edit outside `outputs/expert-reviews/` for the reviewers and the aggregator, and, for the fixer, outside the repository and on the protected files (`CLAUDE.md`, `CLAUDE.local.md`, decisions, `.env`, `uv.lock`, git's files). Reading or checking the scripts stays allowed |

**Why in `settings.json`:** a hook declared inside a subagent's own definition silently didn't run in the first review (2026-11-01).

A project hook always runs, and the hook input names the calling agent (`agent_type`), so the guard applies only to the review agents and leaves your main session alone.

**Audit log:** every call the guard checks for those subagents is logged, allowed or blocked, one line each, in `outputs/expert-reviews/guard.log` (git-ignored).

It shows what the review agents did, and proves the guard runs: verified live on 2026-11-01 without restarting Claude Code.

The guard inspects command text: it catches mistakes, but it is not a security boundary. The agents' instructions forbid the same things. Its behavior is tested in `tests/test_expert_review_guard.py`.

## The expert review's scripts

Mechanical steps of the skill, run by the orchestrating session, never by the review agents:

| Script (`skills/expert-review/scripts/`) | What it does | Why |
|---|---|---|
| [check_hygiene.py](skills/expert-review/scripts/check_hygiene.py) | Checks every file git would commit for absolute paths of a personal machine, secrets, broken links, unknown ids, and UK spellings | Things with right or wrong answers are checked by a script, not by opinion |
| [check_citations.py](skills/expert-review/scripts/check_citations.py) | Checks that each finding's file, line and quoted text exist | Reviewers' findings are verified against the files before anyone trusts them |
| [save_report.py](skills/expert-review/scripts/save_report.py) | Saves the aggregator's report, returned as text, to `report.md` | Subagents can't write report files themselves |

## The expert review in short

![The expert review: independent reviewers, mechanical checks, one verifier, one fixer, guarded by the hook](assets/expert-review.png)

*Source: [assets/expert-review.mmd](assets/expert-review.mmd)*

```
/expert-review [all | <path>] [--roles python-expert,accuracy,…] [--max-findings 15] [--report-only]
```

1. A hygiene script checks the repository mechanically: local paths, secrets, links, ids, US English.
2. One reviewer per role reads the scope independently and writes its findings, each with a quoted location, the options to fix it and a recommendation.
3. A script checks every citation against the files.
4. An aggregator verifies each finding, merges duplicates, re-rates severity, gives each item a handling (fix, question, report) and returns the report; a script saves it as `report.md`.
5. A fixer fixes only what can't change meaning (typos, broken links, stale indexes; in code, only typos in comments and docstrings) and turns every other item into an open question (`EQ-`, `RQ-`) with its options and recommendation. Nothing is committed: you review its changes with `git diff`.
6. You answer the questions one at a time; each answer becomes a decision or a change to the docs.

- **Output:** `outputs/expert-reviews/<date>-<scope>/` (git-ignored): `run.md`, `checks/`, `roles/`, `report.md`, `changes.md`.
- **Questions while it runs:** the skill may ask you about the scope, a focus area, or an item whose handling is unclear.
- **Never touches the cluster:** checks that need it are listed in the report as *proposed checks*, for you to approve and run.
- **Roles:**
  - Eight now: `python-expert`, `ml-engineer`, `hpc-engineer`, `reproducibility`, `researcher`, and for the docs `accuracy`, `coherence`, `reader`.
  - Three more (`methodology`, `timeseries`, `merging`) when their material exists.
  - See [references/roles.md](skills/expert-review/references/roles.md).
