# Research decisions

Decisions about the research and its documentation: methods, datasets, metrics, settings, the protocol, and how the research docs themselves are organized.

Technical and organizational decisions (the repository, the environment, the cluster) are [engineering decisions](../../engineering/decisions/README.md) (`ED-`).

**Decisions are rationale, not the documentation.**

How things work is described in the research docs ([literature](../literature/README.md), [knowledge](../knowledge/README.md), [method](../method/README.md), this area's READMEs), which link here for the *why*.

## Rules

The same rules and template as the [engineering decisions](../../engineering/decisions/README.md#rules), with these differences:

- **Ids:** `RD-NNNN`, in files `RD-NNNN-short-slug.md`; the next id is the **highest id used** (below the index) plus one. Ids never change and are never reused.
- **Questions they answer** are research questions (`RQ-NNNN`, [questions/](../questions/README.md)).
- **Only when real alternatives were weighed:** a decision is written when serious options were considered and rejected, and the reasons would otherwise be lost. A choice with no serious alternative gets its why in one sentence of the doc that describes it, and a doc that already lays out its options and the reason for the choice needs no decision. Options are never invented to fill the template.

## Index

| Id | Decision | Status | Date |
|---|---|---|---|
| [RD-0001](RD-0001-literature.md) | Papers: bibkeys, PDFs kept local, verified distillation notes as the source of truth | accepted | 2026-11-02 |
| [RD-0003](RD-0003-update-methods.md) | The update methods and their forms | accepted | 2026-12-14 |
| [RD-0004](RD-0004-second-architecture.md) | A second architecture: TimesNet | accepted | 2026-12-14 |
| [RD-0005](RD-0005-datasets.md) | No datasets beyond the seven | accepted | 2026-12-14 |
| [RD-0006](RD-0006-per-window-normalization.md) | Per-window normalization on for both models, off as a variant | accepted | 2026-12-15 |

**Highest id used:** RD-0006. The next decision takes the number after it, even if decisions with lower numbers have been deleted.
