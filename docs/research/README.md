# Research

What the research is about and how it's done. How the repository's machinery works (setup, the cluster, runs, checks) is in [engineering/](../engineering/README.md).

The area is built step by step, and every part is checked against its sources before it's marked done.

## Reading order

New to the research? Read in this order; the [contents](#contents) below say what each folder holds.

1. [knowledge/](knowledge/README.md): the general concepts, in their own reading order.
2. [literature/](literature/README.md): the verified paper notes, and what each paper is about.
3. [method/](method/README.md): what this work does: its research questions, scenarios, update methods, candidate datasets and the protocol's data handling; experiments and findings are planned.
4. [decisions/](decisions/README.md) and [questions/](questions/README.md): the research decisions and open research questions.

## Contents

| Folder | What it holds |
|---|---|
| [literature/](literature/README.md) | What others published: one note per paper, the bibliography ([references.bib](literature/references.bib)), and code references |
| [knowledge/](knowledge/README.md) | General theory, one concept per doc, independent of this thesis: signals, time series, data preparation, evaluation, anomaly detection, drift, models, learning |
| [method/](method/README.md) | Everything specific to this work: research questions, scenarios, update methods, candidate datasets and the protocol's data handling (written); metrics, experiments and findings (planned) |
| [decisions/](decisions/README.md) | Research decisions (`RD-`): why the research and its docs work the way they do |
| [questions/](questions/README.md) | Open research questions (`RQ-`) |

Each area answers a different question:

- **literature:** what does a source say? (one note per source, traceable to its pages)
- **knowledge:** what does a concept mean? (built from the literature notes and reference pages)
- **method:** what do *we* do, and what did we find? (links to knowledge for the concepts it uses)

## Ids

| Type | Id | Example |
|---|---|---|
| Paper or code reference | bibkey: first author's surname (or the organization) + year + first meaningful title word, lowercase ASCII | `ilharco2023editing` |
| Research question | `RQ-NNNN` | — |
| Research decision | `RD-NNNN` | — |
| Experiment | `e<NNNN>-<slug>` ([ED-0032](../engineering/decisions/ED-0032-experiment-ids.md)) | `e0001-joint-vs-merge` |

- **Anonymous submissions** get `anon<year><word>` (e.g. `anon2026quasi`), renamed once their authors are known.
- A bibkey never changes otherwise, and is never reused.
- Research decisions and questions live in [decisions/](decisions/README.md) and [questions/](questions/README.md), with the same rules as the engineering ones.

## Rules

- **Papers are sources, read-only:** their PDFs stay on your machine and are never committed, and each entry in `references.bib` says where to get the paper. Where they live: [literature/README.md](literature/README.md#rules); why: [RD-0001](decisions/RD-0001-literature.md).
- **No earlier notes are copied in:** knowledge enters this area only through notes written from, and checked against, the sources.
- **Public sources can be cited and linked** (papers, books, reference pages, public code); every choice is still justified on its own merits ([ED-0018](../engineering/decisions/ED-0018-self-contained-repository.md)).
