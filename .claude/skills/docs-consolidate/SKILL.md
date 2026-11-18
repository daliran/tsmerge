---
name: docs-consolidate
description: "Consolidate the repository's documentation into one clean, consistent, compact and readable whole, taking what is written as true: one home per fact, decisions folded and questions merged or cleared, context before facts, indexes, reading orders, glossary and figures in step. A lead plans the work as tasks; analysts, writers and an editor carry it out in phases; a checker verifies the result. Agents pause on real issues and the user is asked during the run. Every major change is in a plan the user approves first. Incremental: each run starts from what changed since the last one. Not a review. Launched manually only, with /docs-consolidate. Reads the whole repository, writes only in docs/ (plus references and stale facts in READMEs and CONTRIBUTING.md). Never runs git commands that change the repository."
argument-hint: "[--plan-only] [--full] [--resume <run folder>]"
disable-model-invocation: true
---

# Docs consolidation

After rounds of reviews, answered questions and new docs, documentation drifts: facts repeated in several places, decisions refined by later decisions, questions written against text that has since changed, pages that list facts without saying why they matter.

This skill turns it back into documentation a person reads from start to end with ease, and that the thesis work can rely on.

**The measure of success:** at the end of a run, the user reads the docs and finds them clean, compact and clear. Every page explains its context before its facts ([style](references/style.md)).

**It consolidates; it doesn't review.**

- What is written is taken as true. The skill changes how the docs say things, and how the knowledge is organized, never what they say.
- It doesn't look for gaps, risks or improvements: that is the [expert review](../expert-review/SKILL.md)'s job.
- It reports only **real issues** it meets while working: places that disagree, text whose current meaning can't be told, references that lead nowhere, questions the docs seem to answer. Those go to the user **during the run**, so they are settled before the work goes on.

You, the agent running this skill, are the **coordinator**: you spawn the agents, relay their questions to the user, pass the answers back, and report. You don't edit the docs yourself, except as step 10 allows.

## What it reads and writes

| | Paths |
|---|---|
| **Reads** | the whole repository: the docs, and the code, scripts and configuration they describe |
| **Writes** | `docs/`, following the [policy](references/policy.md) |
| **Writes, only references and stale facts** | every other `README.md`, and `CONTRIBUTING.md`: a link, a path, a name, an id or a count that no longer matches |
| **Never writes** | code, scripts, tests, `.claude/` (except its state file, written by the coordinator), `CLAUDE.md`, `CLAUDE.local.md`, `.env`, `uv.lock` |
| **Literature notes** | `docs/research/literature/*.md`: links and formatting only, never their wording (they are verified distillations of their papers); `references.bib` untouched |

What the repository's own conventions say comes first: `CLAUDE.md`, `docs/README.md`, the folder READMEs, and the decisions and questions READMEs (`docs/engineering/decisions/`, `docs/engineering/questions/`, `docs/research/decisions/`, `docs/research/questions/`).

## Manual only

The user launches this skill, with `/docs-consolidate`; an agent never does. When the docs look like they need it (after several reviews or many answered questions, or before writing the thesis chapters), suggest it in one line and let the user launch it.

## Runs over time

The skill is run more than once, and the runs converge:

- **The first run is full,** and may be destructive: it folds decisions, moves facts to their home, restructures files, adds the documents the plan approves, rewrites the open questions against the new structure, and repoints every reference.
- **Later runs are incremental.** They start from the **state file**, `.claude/docs-consolidate-state.md`: the commit the previous run started from and what it left over. The lead plans work only for the files changed since then (`git diff <base commit>`, plus uncommitted changes), the files those changes affect, and the left-over items. `--full` plans everything instead.
- **No work for its own sake.** No agent looks for things to do, restyles text another run already settled, or turns a preference into a change. A run on unchanged docs ends with "nothing to consolidate".
- **The repository is whole at the end.** It may be inconsistent while the agents work; the checks pass when the run ends.

## Arguments

- **`--plan-only`**: stop after the plan is approved (step 4). Nothing is changed.
- **`--full`**: plan everything, not only what changed since the last run. The first run is always full.
- **`--resume <run folder>`**: continue an interrupted run: read `run.md` and `state.md` there and resume at the step recorded.

## Agents

Agents are organized by **task**, not by folder ([roles](references/roles.md)):

| Role | Agent type | Does |
|---|---|---|
| **Lead** | `docs-consolidator` | Reads the docs and writes the plan: the tasks, each with its role and the files it writes |
| **Analyst** | `docs-consolidator` | Consolidates the content: one home per fact, decisions folded, questions merged, re-presented or cleared, conflicts raised |
| **Writer** | `docs-consolidator` | Makes the text easy to read: context first, simple explanations, readable Markdown |
| **Editor** | `docs-consolidator` | Holds it together: indexes, reading orders, glossary, mirrored links, the inventory, retired ids, figures and diagrams, checks |
| **Checker** | `docs-consolidate-checker` | Verifies the result against the [target state](references/target-state.md), read-only |

A role with much work runs as **several instances** on disjoint task sets; within a phase, no two instances write the same file.

Both agent types are guarded by the hook `.claude/hooks/agent_guard.py`: no cluster commands; `docs-consolidator` writes only `docs/`, READMEs, `CONTRIBUTING.md` and the run folder; the checker only the run folder. The policy narrows that further.

## Cost

A full run spawns the lead, one to three instances of each working role (as the plan's size needs), the editor and the checker: typically 6 to 10 agents, plus resumes after each question round and one repair pass. An incremental run spawns only the roles its plan needs. Say so in one line, with the number, before starting step 5.

## Hard rules

- **Major changes only from the approved plan.** New, split, merged, moved or renamed files and folders, new kinds of documents, moved homes of facts, folded decisions and deleted assets happen only when the approved plan lists them ([policy](references/policy.md#major-changes-need-the-approved-plan)).
- **Take the docs as given.** Change wording, order, structure, links and figures, never meaning. New documents are views derived from what the docs say, or new homes for facts already stated.
- **Real issues only.** An issue is real when the agent can't finish its task without choosing. Gaps, risks, improvements and style preferences are not issues.
- **Ask, don't guess.** An agent that meets a real issue records a question, finishes everything that doesn't depend on it, and pauses ([question protocol](references/question-protocol.md)).
- **Options and a recommendation, always.** Every question to the user explains the situation, gives the options with what each would change, and recommends one.
- **One writer per file per phase.** Agents edit only the files their tasks assign, plus their files in the run folder; anything else goes in a hand-off.
- **Ids stay permanent.** Retired numbers are never reused. New ids are allocated by the coordinator only.
- **Links follow every change.** Whatever is renamed, moved, folded or deleted, every link, anchor and id mention pointing to it is updated, everywhere the skill may write. Mentions in files it may not write (code, `CLAUDE.md`, `.claude/`) are listed in the report for the user.
- **The project's rules win.** `CLAUDE.md` and the conventions apply to every change: US English, acronyms spelled out, describe the present, knowledge docs general, figures in `assets/` beside their docs.
- **No git changes.** No agent runs git commands that change the repository, and nothing is committed.
- **Keep your context small.** You read the agents' replies, the question files and `state.md`, not the docs or the agents' full logs.

## Files

| File | Use |
|---|---|
| [references/roles.md](references/roles.md) | Each role: its tasks, what it may write, when it runs |
| [references/knowledge-model.md](references/knowledge-model.md) | How the knowledge is organized: document types, homes and views, the candidates the lead considers |
| [references/target-state.md](references/target-state.md) | What consolidated docs look like: the checklist every agent works toward and the checker verifies |
| [references/policy.md](references/policy.md) | What agents may change, how decisions are folded and questions cleared, what is a real issue |
| [references/style.md](references/style.md) | How the text is written: context first, easy to read |
| [references/question-protocol.md](references/question-protocol.md) | How agents pause on a question, how the coordinator asks the user and resumes them |
| [references/lead-prompt.md](references/lead-prompt.md) | Prompt of the lead |
| [references/agent-prompt.md](references/agent-prompt.md) | Prompt of every working role |
| [references/check-prompt.md](references/check-prompt.md) | Prompt of the checker |
| [references/plan-template.md](references/plan-template.md) | Shape of `plan.md` |
| [references/changes-template.md](references/changes-template.md) | Shape of each agent's change log and of the final `changes.md` |

## Steps

1. **Preflight.**
   - Run `git status --porcelain`. If it lists anything, tell the user that the consolidation would mix with their uncommitted changes, and go on only if they confirm.
   - Run `scripts/check.sh`. If it fails, tell the user and go on only if they confirm; the failures are recorded and fixed during the run.
   - Read the state file. If it records a previous run and `--full` wasn't given, this run is incremental from its base commit. If that commit isn't in the history (`git cat-file -e <hash>`), say so and run full. No state file: the run is full.
   - Load `SendMessage` with ToolSearch (`select:SendMessage`), to resume paused agents. If it isn't available, see [the question protocol](references/question-protocol.md#when-an-agent-cant-be-resumed).
2. **Prepare the run folder:** `outputs/docs-consolidations/<YYYY-MM-DD>/`, with `-2`, `-3`… if it exists, and the subfolders `questions/`, `changes/`, `handoff/` and `progress/`. Write `run.md` (date, arguments, full or incremental with the base commit, `git log -1 --oneline`, the check results) and `state.md` (current step, the highest id used of each kind, the agents and their status). Keep `state.md` current after every step.
3. **Plan.** Spawn the lead (`Agent`, `subagent_type: docs-consolidator`) with [references/lead-prompt.md](references/lead-prompt.md). It writes `plan.md` following [references/plan-template.md](references/plan-template.md). Run the [question round](#question-round) until it is done. If the plan is empty, tell the user there is nothing to consolidate, update the state file (step 11) and stop.
4. **Approve the plan.** Show the user the plan's Summary (not the whole plan) and its path, then ask with the multiple-choice prompt: approve, approve with changes (the user says which), or stop. Only what is approved happens. Record it in `run.md`. With `--plan-only`, stop and report.
5. **Content.** Spawn the analyst instances on their task sets, in one message so they run in parallel, with [references/agent-prompt.md](references/agent-prompt.md). Wait for all; run the question round until all are done.
6. **Writing.** Spawn the writer instances in parallel. They make the text easy to read, without changing what it says. Question round.
7. **Editing.** Spawn the editor. It applies the hand-offs, repoints every retired or renamed id, file and anchor, rebuilds the indexes, reading orders, glossary and inventory, settles the figures and diagram sources, and runs the checks until they pass. Question round.
8. **Render.** The guard keeps agents from running `scripts/render_diagrams.sh`: run it yourself for the diagram sources the editor changed (it lists them), then `scripts/check.sh`.
9. **Check and repair.** Spawn a new checker (`subagent_type: docs-consolidate-checker`) with [references/check-prompt.md](references/check-prompt.md). It writes `check.md`. If it found something, run the question round for its real issues, then resume (or spawn) the roles that own the findings with `check.md` as their task list, then the editor again. One repair pass only: what is left goes to the next run.
10. **Last fixes.** If the checks fail after the repair, or a few mechanical findings are left (a typo, a broken link), fix them yourself. Everything else is left over.
11. **Record the run** in the state file, `.claude/docs-consolidate-state.md`: the date, the base commit (the `HEAD` of step 2; the user commits the run on top of it), full or incremental, the retired ids with what they were folded into, and the left-over items with their role. Overwrite the previous content: git keeps it.
12. **Report.** Merge `changes/*.md` into `changes.md` following [references/changes-template.md](references/changes-template.md), with a shell command if they are long. Then report to the user:
    - **What changed:** a few lines per area of the docs: what was rewritten, the documents created, merged or removed, the decisions folded, the questions merged, re-presented or cleared, the figures and diagrams changed.
    - **Your answers:** each question asked during the run, one line, with what it became.
    - **Outside the docs:** the READMEs and `CONTRIBUTING.md` lines updated, and the mentions in files the skill may not write (code, `CLAUDE.md`, `.claude/`) that still point to something changed.
    - **Left over:** what the state file carries to the next run.
    - **Checks:** the result.
    - **Files:** links to `plan.md`, `changes.md`, `check.md` and the state file. Say that nothing is committed, that the changes can be reviewed with `git diff`, and that the state file is committed with them.

## Question round

Run this whenever an agent replies **paused**, and after the check. The full protocol is in [references/question-protocol.md](references/question-protocol.md); in short:

1. Wait until every running agent has replied **done** or **paused**. Don't poll.
2. Read `questions/*.md` for the new questions, and after the check the rows of kind *real issue* in `check.md`. Ask once what two agents raised twice.
3. Ask the user **one question at a time**: a full explanation in the message (the situation, what each side says, with links; why it matters; what each option would change), then the multiple-choice prompt with the recommended option first, marked "(Recommended)".
4. Write each answer to `answers.md`, with what it becomes (a text fix, a change to an existing decision, a new decision, a cleared question, or a new open question when the user can't answer now) and any id allocated. Update `state.md`.
5. Resume each paused agent with `SendMessage`, giving it its answers and ids. Repeat until no agent is paused.

## When the Agent tool is unavailable

Do the phases yourself, in order, writing each change log before starting the next, and ask the user at the same points. Say in `run.md` that the run had no separate agents.
