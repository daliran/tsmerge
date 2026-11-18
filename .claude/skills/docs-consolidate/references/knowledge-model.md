# Knowledge model

How the knowledge of this repository is organized, so that a person understands the thesis and its setup, and the work can be built on it. The lead compares the docs with this model and proposes, in the plan, the documents, folders and views that are missing or misplaced. Nothing is created without an approved plan.

The model is a target, not a fixed layout: the lead adapts it to what the docs hold, and proposes changes when a better organization serves the reader.

## Principles

- **Every fact has one home.** Each document type below says which facts it is the home of. Every other document that shows them is a **view**: it presents them from another angle (a summary, a map, a table) and links to the home.
- **Views are derived, never invented.** A view says nothing its homes don't say. If drawing it needs a fact no home states, that is a real issue for the user, never a guess.
- **Two areas, the same rules.** `docs/engineering/` says **how** the work is run (the environment, the cluster, the runs, the tooling); `docs/research/` says **what** is studied and why (the literature, the general knowledge, the method). Both have an index with a reading order, one home per fact, context before facts, decisions and open questions. `docs/README.md` introduces both.
- **General before specific.** In `docs/research/knowledge/`, generic concepts come first, time-series concepts under `time-series/`, and nothing project-specific: that belongs in `method/`.
- **Each reader has a way in.** A newcomer to the field, someone setting up the environment, someone answering an open question and someone looking for a reason each have a path from an index.

## Document types

| Type | Answers | Home of | Kind |
|---|---|---|---|
| **Index and reading order** (`README.md` files) | Where do I start, what do I read next? | Nothing: links and one line each | Navigation |
| **Engineering docs** (`docs/engineering/*.md`) | How is the environment set up, how do runs work, how is the cluster used? | The procedures and facts of each topic | Home |
| **Overview and inventory** (`docs/engineering/overview.md`) | What is in the repository, and why each file exists? | The one-line purpose of every file | Home |
| **Literature notes** (`docs/research/literature/*.md`) | What does this paper say, verified? | What each paper states, with pages | Home, frozen: links and formatting only |
| **Knowledge docs** (`docs/research/knowledge/**`) | What is this concept, in general? | One concept each, with its sources | Home |
| **Glossary** (`docs/research/knowledge/glossary.md`) | What does this word mean? | Nothing: one line per term, linking its doc | View |
| **Method docs** (`docs/research/method/`) | What does this thesis do: protocol, experiments, findings? | The project-specific choices and results | Home |
| **Decisions** (`ED-`, `RD-`) | Why is it so? What was ruled out? | The reasons and the rejected options | Home |
| **Open questions** (`EQ-`, `RQ-`) | What is not decided yet? | What is unknown, with options and a recommendation | Home |
| **Figures and diagrams** (`assets/` beside their docs) | What does it look like? | Nothing: views of the text, drawn by a script or from a `.mmd` source | View |

## Candidates the lead considers

Proposed only when the docs hold enough to derive them, and when they make the docs clearly easier to follow:

- **a concept map** of the knowledge docs, drawn from their Builds on links;
- **a traceability table** linking research questions, decisions and experiments, once experiments exist;
- **a reading order** for an area that lacks one, or one that no longer matches the Builds on links;
- **one doc per concept:** splitting a doc that holds two concepts, or merging two that hold one;
- **a decision folded** into the one it refines ([policy](policy.md#folding-decisions)).

## Changing the structure

Adding a document type, a folder or a set of documents, splitting or merging files, or moving the home of a fact is a **major change**: the lead proposes it in the plan's Structure changes, with what each new document contains, the homes it takes or leaves, and its task, and it happens only once the user approves the plan.

When an approved change departs from a documented convention (a README's rules, a decision about the layout of the docs), the task that makes the change also updates that convention, and the editor updates the indexes and the inventory.
