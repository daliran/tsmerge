---
name: expert-review
description: "In-depth review of the whole repository, code and docs, by a panel of independent expert reviewers (Python, ML engineering, HPC/Slurm, reproducibility, research, and the docs' accuracy, coherence and readability). An aggregator verifies every finding and writes a report with options and a recommendation for each item; a fixer then fixes the mechanical slips and turns everything else into open questions. Launched manually only, with /expert-review. Never touches the cluster, never changes code."
argument-hint: "[all|<path>] [--roles role1,role2] [--max-findings N] [--report-only]"
disable-model-invocation: true
---

# Expert review

A panel of independent reviewers, each playing one expert role, reads the whole repository (code and docs) and reports what that expert would find, with the options to fix each problem and a recommendation.

Scripts check every citation and the repository's hygiene mechanically.

A separate aggregator then verifies each finding against the files, merges duplicates, drops what doesn't hold, and writes one report by severity, giving each item a handling.

A fixer applies the handlings: it fixes the mechanical slips, and turns everything else into open questions (`EQ-`, `RQ-`), each with its options and a recommendation.

The pattern is **find** (independent, in parallel) → **check** (mechanical) → **verify** (one aggregator) → **fix and ask** (one fixer) → **report**. Reviewers never see each other's output.

**Agreement between roles is not evidence:** AI reviewers make correlated errors, so the report ranks by verified impact, not by how many roles raised a point.

**After the run:** the user answers the open questions one at a time; each answer becomes a decision or a change to the docs, and the question is deleted. A later review checks that nothing is left.

## Manual only

Only the user launches this skill, with `/expert-review`. When a change would benefit from it (a new area, a reworked workflow, many changes at once, before relying on a setup), suggest it in one line, with a scope, and let the user launch it.

## Cost

One subagent per role, plus the aggregator and the fixer: 10 with the default set, each reading a large part of the repository. Say so in one line before starting, with the roles.

## Arguments

- **Scope** (first argument, default `all`):
  - `all`: the whole repository, code and docs: every file git tracks or would track (`git ls-files --cached --others --exclude-standard`);
  - a path: only that file or folder, read in the context of what it depends on.
- **`--roles`**: a comma-separated subset of the roles in [references/roles.md](references/roles.md). Without it, the default set for the scope listed there.
- **`--max-findings N`**: the cap per reviewer on Medium and Low findings (default 15). Critical and High are never capped.
- **`--report-only`**: stop after the report: nothing is fixed and no question is created.

## Hard rules

- **The reviewers and the aggregator are read-only.** They write only in the run folder. No git writes, no installs, no `uv sync`.
- **The fixer changes only what can't change meaning,** as the [fix policy](references/fix-policy.md) says: typos, broken links, stale indexes and counts, formatting, and in code only typos in comments and docstrings. Everything else becomes an open question. It never changes what code does, a decision, or the agent instructions (`CLAUDE.md`, `CLAUDE.local.md`), and never commits: the user reviews its changes with `git diff`.
- **Never the cluster.**
  - No agent, the orchestrator included, runs `ssh`, `scp`, `rsync`, Slurm commands, or anything in `scripts/cluster/` or `scripts/start-session.sh` during a review.
  - Nor `scripts/run_local.sh` or `scripts/render_diagrams.sh`, which write outside the run folder.
  - Checks that need the cluster are listed in the report as **proposed checks**, for the user to approve and run.
  - A hook enforces this for the reviewer, aggregator and fixer subagents: `.claude/hooks/agent_guard.py`, registered in `.claude/settings.json`, acts only when the caller is one of them.
    - It blocks commands that run a cluster or network program or a cluster script.
    - It blocks Write/Edit calls outside `outputs/expert-reviews/` for the reviewers and the aggregator; for the fixer, outside the repository and on the protected files (agent instructions, decisions, `.env`, `uv.lock`, git's files, and the guardrails: `.claude/settings*.json`, `.claude/hooks/`, `.claude/agents/`, `.githooks/`, `scripts/check.sh`).
    - Reading and checking those scripts stays allowed.
    - It inspects command text, so it is a guardrail, not a security boundary: the rules above still apply.
- **Only local, read-only checks** on the repository: reading and searching files, `scripts/check.sh`, linters, short inspections with `python -c`, read-only git, official documentation on the web.
- **Independence.** Every reviewer gets the same scope and the same rules, and nothing else: no other role's output, no hint of expected findings, no conclusions of your own.
- **Evidence or nothing.** Every finding cites `path:line` and quotes one line from it. Unverifiable findings are marked as such, never presented as fact.
- **The project's rules win.** Reviewers judge against `CLAUDE.md`, `CONTRIBUTING.md`, the folder READMEs and the decisions. An accepted decision is not a finding without new evidence; an open question is not a new finding.
- **Options and a recommendation, always.** Every finding, every report item and every question it creates gives the options to fix it, with their consequences, and a recommendation.
- **Ask when it makes the result better.** The orchestrator may ask the user high-level questions while the review runs: the scope or a focus area before spawning the reviewers, an item whose handling is unclear before the fixer runs, and what the fixer reports under "Needs the user". One question at a time, with the options and a recommendation. Decisions on the findings themselves wait for the open questions.
- **Keep your context small.** As orchestrator, don't read the role files or the full report: relay the aggregator's summary and the report's path.

## Steps

1. **Settle the run with the user, if needed.** If the scope or the focus is unclear (for example, a part of the repository changed a lot, or a role has almost no material yet), ask before spawning anything.
2. **Prepare the run folder:** `outputs/expert-reviews/<YYYY-MM-DD>-<scope>/` (a path scope uses its last component; add `-2`, `-3`… if it exists), with `roles/` and `checks/`.
   - Write `run.md`: date, scope, roles, cap, `--report-only` or not, and the commit (`git log -1 --oneline`, plus "uncommitted changes" if `git status --porcelain` isn't empty).
   - If the repository has uncommitted changes and the run isn't `--report-only`, tell the user that the fixer's changes would mix with theirs, and go on only if they confirm.
3. **Pick the roles:** `--roles`, or the default set for the scope in [references/roles.md](references/roles.md). Tell the user in one line which roles run and how many agents that is.
4. **Hygiene check:** `uv run --locked python .claude/skills/expert-review/scripts/check_hygiene.py <run dir>` writes `checks/hygiene.md`.
5. **Spawn the reviewers, all in one message**, so they run in parallel: one `Agent` call per role, `subagent_type: expert-reviewer`, with the prompt from [references/reviewer-prompt.md](references/reviewer-prompt.md).
   - Fill in the role's brief and id prefix ([references/roles.md](references/roles.md), [references/finding-format.md](references/finding-format.md)), the scope, the cap and the output path `<run dir>/roles/<role>.md`.
6. **Wait** for every reviewer. Don't poll and don't predict results. If one fails, note it in `run.md` and continue with the others.
7. **Citation check:** `uv run --locked python .claude/skills/expert-review/scripts/check_citations.py <run dir>` writes `checks/citations.md`.
8. **Spawn the aggregator:** one `Agent` call, `subagent_type: expert-review-aggregator`, with the prompt from [references/aggregator-prompt.md](references/aggregator-prompt.md) and the run folder.
   - Subagents can't write report files, so it **returns** the report as text, following [references/report-template.md](references/report-template.md), after a short summary: the counts by severity and by handling, the five most important items and the number of proposed checks.
9. **Save the report** without reading it into your context:
   - `uv run --locked python .claude/skills/expert-review/scripts/save_report.py <run dir> <aggregator output file>`, where the output file is the path the `Agent` tool gave when the aggregator was launched.
   - It writes `report.md` unchanged.
   - With `--report-only`, go to step 12.
10. **Spawn the fixer:** one `Agent` call, `subagent_type: expert-review-fixer`, with the prompt from [references/fixer-prompt.md](references/fixer-prompt.md) and the run folder.
    - If it replies with items under **Needs the user**, ask the user about each, one at a time, then give it the answers with `SendMessage` (load it with ToolSearch, `select:SendMessage`) and wait again.
11. **Check the fixer's work:** its reply is a report, not proof.
    - Run `git status --short` and `scripts/check.sh`. Every changed file must be in `changes.md`, and the checks must pass.
    - In `git diff` of any file under `tsmerge/`, `scripts/` or `tests/`, only comments and docstrings may have changed.
    - Run the regenerate commands it listed (`scripts/render_diagrams.sh`, a `make_figures.py`), then the checks again.
    - Don't revert anything yourself: report what is wrong.
12. **Check the guard's log:** `outputs/agent-guard.log` lists every call the review agents made, allowed or blocked. Note in `run.md` how many were blocked, if any, and mention them to the user.
13. **Report to the user:**
    - the aggregator's summary, and the report's path as a clickable link;
    - the counts by severity and by handling;
    - the fixes made (a count and the files), and the questions created or updated, one line each with the id linked to its file;
    - the proposed checks that need their approval;
    - anything wrong found in step 11, and the guard's blocked calls;
    - that nothing is committed, and the changes can be reviewed with `git diff`.
    - Then offer, in one line, to go through the open questions one at a time.

## When the Agent tool is unavailable

Run the roles one after another yourself, writing each role file before starting the next and never rereading an earlier one while reviewing.

Then run the citation check and do the aggregation as a separate pass, and the fixes as a third.

Say in `run.md` that the reviewers were not independent.
