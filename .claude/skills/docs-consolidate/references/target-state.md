# Target state

What the docs look like when the consolidation is done. Every agent works toward it; the checker verifies it, item by item, and nothing else.

The goal: docs that explain the thesis, its knowledge and its setup clearly and compactly. The measure: a reader finds them clean, clear and easy to follow, not a burden.

In an incremental run, the checklist applies to the files in the plan's scope and to how they fit with the rest.

## Navigation

- **N1. One entry point.** `README.md` at the root presents the project in a few lines; `docs/README.md` sends a reader to each area.
- **N2. A reading order per area.** Each area's index (`docs/engineering/README.md`, `docs/research/README.md`, `docs/research/knowledge/README.md` and the folder READMEs it points to) opens with a reading order for someone new. Each step says in one line what the reader gets from it.
- **N3. Indexes are complete.** Every doc is reachable from its folder's README. The decision and question indexes list every entry and no retired one; their "highest id used" lines are current. The inventory of `docs/engineering/overview.md` lists every file.
- **N4. Organized as the knowledge model says.** Each document type has its place, each reader a way in, and every view matches its homes.

## Content

- **C0. Context before facts.** Every file, section, decision and open question first explains the situation and why it matters, then gives the facts ([style](style.md#context-before-facts)).
- **C1. One home per fact.** Each fact is stated in full once, in its home. Elsewhere it is summarized in a few words with a link, or left out. Indexes hold no fact of their own.
- **C2. No contradictions.** No two places say different things about the same fact: docs, decisions, glossary, figures, READMEs.
- **C3. Decisions state what holds now.** Each decision reads as the current choice, its problem first. No decision only refines another one. **Changes** lines record only real changes of choice.
- **C4. Open questions match the docs.** Each question is written against the current docs, links to what exists now, gives its options and a recommendation, and carries no notes about how or when it was raised. No two questions ask the same thing; none is already answered by the docs.
- **C5. Knowledge docs are general.** Nothing project-specific in `docs/research/knowledge/`; each doc covers one concept and gives its sources.
- **C6. Terms.** The glossary's terms are used consistently; every glossary entry links to the doc that explains it; every acronym is spelled out at its first use in each document.

## Links and ids

- **L1. Cross-links where they help.** A fact that depends on another doc, decision or question links to it. Builds on and Used by links mirror each other.
- **L2. No dead references.** No link, anchor or id points to something that doesn't exist. The checks pass.
- **L3. Ids are bookkept.** Retired numbers are never reused, and nothing refers to them as if they still existed.

## Figures

- **F1. Figures support the text.** A concept, process or comparison that is hard to follow in words has a figure, in the `assets/` folder beside the doc that shows it.
- **F2. Figures match the text.** Every figure and diagram says what its text says; every render is current with its source or script.
- **F3. No unused assets.** Every asset is shown somewhere and listed in its `assets/README.md`.

## Writing

- **W1. Style.** The text follows [style.md](style.md): context first, simple explanations, no process wording, no filler.
- **W2. Language and formatting.** US English, no typos, readable Markdown as `CLAUDE.md` says: a blank line between blocks, short paragraphs, one idea per line, lists for what enumerates.
- **W3. Easy to follow.** Read in the reading order, no passage makes the reader stop and decode: no fact before its context, no paragraph so dense it must be read twice, no section that starts cold, no term used before it is explained or linked.
- **W4. The present.** Committed files say how things are now: no old paths, names or ids, no "was", "moved from" or dated change logs, outside a decision's **Changes** lines.
