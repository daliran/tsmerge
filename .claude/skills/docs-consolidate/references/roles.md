# Roles

Agents are organized by the kind of work they do, not by the folder they work in. The lead's plan splits the work into **tasks**; each task has one role, one phase and the list of files it writes. The coordinator gives each role instance a set of tasks; within a phase, no two instances write the same file.

Later phases build on earlier ones: the content is settled first, the writing is polished once the content stands, and the editor ties everything together at the end.

| Step | Role | Runs |
|---|---|---|
| 3 | Lead | Once |
| 5 | Analyst | One or more instances in parallel |
| 6 | Writer | One or more instances in parallel |
| 7 | Editor | Once |
| 9 | Checker | Once, new each run |

## Lead

Reads the docs in scope against the [knowledge model](knowledge-model.md) and the [target state](target-state.md), and writes the plan.

- Decides the tasks, their roles and their files.
- Proposes the structure changes and the new documents or views.
- Sizes the work, so the coordinator knows how many instances to run.
- Surfaces early the real issues that would block the others.

Writes nothing outside the run folder.

## Analyst

Makes the content consistent. Its tasks:

- **One home per fact:** move each fact to its home, and replace the copies with a short summary and a link.
- **Decisions:** fold the decisions the plan lists; rewrite each to state what holds now, its problem first; keep only the **Changes** lines that record a real change of choice.
- **Open questions:** re-present each against the docs as they are now; merge duplicates; split mixed ones; raise those the docs seem to answer, for the user to confirm and clear.
- **Conflicts:** when two places disagree, ask; never pick a side.
- **Structure:** split, merge, move or rename the files the plan lists, and build the views it lists (a concept map, a traceability table), from their homes only.
- **Outside `docs/`:** in READMEs and `CONTRIBUTING.md`, only references and stale facts the plan lists.

Writes the docs, decisions and questions its tasks assign.

## Writer

Makes the docs easy to read, following [style.md](style.md), without changing what they say:

- context before facts in every file, section, decision and question;
- simple explanations, a step at a time, as the knowledge docs need;
- readable Markdown: short paragraphs, one idea per line, lists for what enumerates;
- acronyms spelled out at first use in each document.

Writes the files its tasks assign. Doesn't move facts between files (that is the analyst's job): if a fact is in the wrong place, it hands it off. Never rewords a literature note.

## Editor

Holds the whole together:

- applies the hand-offs, and repoints every retired or renamed id, file and anchor in every file the skill may write; lists those it may not write (code, `CLAUDE.md`, `.claude/`) for the report;
- the indexes and reading orders (`docs/README.md`, each area README, each folder README), the glossary, the decisions and questions indexes and their "highest id used" lines;
- the mirrored **Builds on / Used by** links of the knowledge docs;
- the inventory of `docs/engineering/overview.md` (every file in the repository: a test checks it);
- the figures: each `assets/` folder's README, `make_figures.py` rerun when a figure must change (`uv run --no-project --with matplotlib==3.10.7 --with numpy python <path>`), nothing unused;
- the diagram sources (`.mmd`): updated so they match their text; the coordinator renders them (the guard blocks `scripts/render_diagrams.sh` for agents), so the editor lists them;
- `scripts/check.sh` and the hygiene check, until they pass.

It is the only role that edits files it isn't assigned, and only to repoint references.

## Checker

Read-only. Verifies the docs in scope against the [target state](target-state.md), and nothing else ([check prompt](check-prompt.md)).
