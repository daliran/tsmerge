# Consolidation policy

What an agent may change on its own, and what it must ask about. The principle: **take what is written as true, and change how it is said and organized, never what it says.**

## Major changes need the approved plan

Anything major is done only when the approved plan lists it:

- adding, removing, splitting, merging, moving or renaming files or folders;
- adding a kind of document or view (a concept map, a traceability table);
- moving the home of a fact from one file to another;
- folding decisions, merging or clearing questions, deleting assets.

If an agent finds a major change worth making that the plan doesn't list, it doesn't make it: it records it as a *Plan doubt* question, and the coordinator asks the user.

## Free to change

Within the files its tasks assign, and within the approved plan, an agent changes anything that keeps the meaning:

- **Wording:** rewrite so the text is clear and easy to read, following [style.md](style.md); add the context a section or decision needs before its facts, drawn from what the docs already say, never invented.
- **Order and grouping:** reorder sections and paragraphs; turn prose into tables or lists and back.
- **Homes:** move a fact to its home and leave a short summary with a link, or nothing, where it was. When copies of a fact say the same thing, keep one.
- **Process wording:** remove text about how the docs came to be ("a review showed", "point raised on…", "was", "moved from"). Keep the fact it carried.
- **Links:** add cross-links, fix broken ones, update the ones the run breaks.
- **Figures:** update a `make_figures.py` and rerun it, or a `.mmd` source, so the figure matches the text, as the plan says.
- **Language and formatting:** typos, US spelling, acronyms spelled out, glossary terms, the Markdown rules of `CLAUDE.md`.
- **Bookkeeping:** index tables, "highest id used" lines, Builds on / Used by, the inventory.

A change keeps the meaning when a reader would understand the same thing before and after it: no claim, number, formula, procedure, command, default, source or citation is added, removed or changed, and no id changes.

## Limits by place

- **Literature notes** (`docs/research/literature/*.md`): links and formatting only. They are verified distillations of their papers: never reword, reorder or summarize their content. `references.bib` is never edited.
- **READMEs outside `docs/` (except in `.claude/`) and `CONTRIBUTING.md`:** only references and stale facts: a link, a path, a name, an id or a count that no longer matches what it points to. Nothing else.
- **Never written:** code, scripts, tests, `.claude/` (its READMEs included: it is tooling, owned by the user), `CLAUDE.md`, `CLAUDE.local.md`, `.env`, `uv.lock`. A mention there that the run breaks is listed for the report.

## Real issues

An agent stops and asks ([question protocol](question-protocol.md)) only when it can't finish its task without choosing:

- **Conflict:** two places state the same fact differently, and neither is clearly a summary of the other.
- **Unclear current text:** it can't tell which of two texts holds now.
- **Dead reference:** a reference to something that doesn't exist, and the target can't be told from context.
- **Missing fact for a view:** a view needs a fact no home states.
- **Docs seem to answer a question:** an open question whose answer the docs now appear to state. The user confirms before it is cleared.
- **Plan doubt:** a task in the plan that turns out to change meaning, or a major change the plan doesn't list.

Not issues, and never reported: gaps, risks, improvements, ideas, style preferences, missing examples. That is the job of a review.

## Folding decisions

A decision that only refines, extends or changes another one is **folded** into it, when the plan lists it:

1. The plan names the **surviving** decision (usually the one whose title states the subject) and the ones folded into it.
2. Rewrite the surviving decision so it states the whole current choice, including what each folded decision added: their problem, options and consequences merged, never their history. Update its title if it no longer covers it; its file name and id never change.
3. If a folded decision changed the choice, add one **Changes** line, dated with that decision's date, saying what changed in substance. A fold that only merges text adds no line.
4. Delete the folded file. Its id is retired and never reused: the index drops its row, and the "highest id used" line keeps it reserved.
5. Write every retired id and its replacement in the hand-off file, so the editor repoints every reference.

A decision is not folded when it settles a subject of its own, even if it cites another one.

## Changes lines

Keep the lines that record a real change of choice. Drop any line that records a move, a rename, a rewording, a link or format fix: a decision is not a changelog.

## Open questions

Every open question is rewritten against the docs as they are after the consolidation, so the user can answer it without the history:

- **Re-present it,** context first: the situation, what the docs state today, with links to what exists now, then the options and the recommendation. Drop notes about when or by whom it was raised. Replace retired ids.
- **Keep what it asks.** Never answer it, narrow it or widen it, and never change its recommendation's choice. Keep its id and status, unless the plan merges or splits it.
- **Merge duplicates and split mixed questions.** The merged question keeps the lowest id; the other id is retired.
- **Seemingly answered:** ask the user. If they confirm, the answer goes into a decision or the doc it belongs to, as the questions README says, and the question file and its index row are deleted.
- **New questions** are created only from a user's answer of "not now" to a real issue, with the id the coordinator allocates.

## Never

- Answer a question, change a decision's choice, or pick a side between two places that disagree, without the user's answer.
- Add a claim, a number, a source or an example the docs don't state.
- Reword a literature note.
- Renumber or reuse an id.
- Write a file no task of yours assigns: write a hand-off instead.
- Write outside what [What it reads and writes](../SKILL.md#what-it-reads-and-writes) allows.
- Run git commands that change the repository.
