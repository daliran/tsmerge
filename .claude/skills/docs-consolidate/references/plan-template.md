# Plan template

The lead writes `plan.md` in this shape. The coordinator shows the user only the Summary section.

```markdown
# Consolidation plan, <YYYY-MM-DD>

**Commit:** <hash and subject> · **Run:** full / incremental from <base hash> · **Checks before:** <pass, or the problems>

## Summary

- **Scope:** all the docs / n files changed since the last run, n affected by them, n left-over items.
- **Agents:** n analysts, n writers, the editor, the checker.
- **Structure changes and new documents:** <one line each, or none>.
- **Decisions:** n folded into n others; n Changes lines dropped.
- **Open questions:** n merged, n split, n to confirm as answered, n re-presented.
- **Facts moved to their home:** n.
- **Readability:** n passages to rewrite so context comes first and the reading is easy.
- **Outside docs/:** n stale references or facts in READMEs and CONTRIBUTING.md.
- **Figures and diagrams:** n created, n updated, n deleted.
- **Questions for the user before starting:** <n, asked and answered, or none>.

## Scope

Full run: "All the docs." Incremental run: the files changed since the base commit, the files they affect (and why), the left-over items from the state file.

## Reading order

The reading order of each area's index, one line each: the file and what the reader gets from it.

## Structure changes and new documents

| Change | Files | Contains | View of / home of | Task | Meaning kept because |
|---|---|---|---|---|---|

## Tasks

| Task | Role | Instance | Step | Writes | Does | Depends on |
|---|---|---|---|---|---|---|
| T-01 | analyst | analyst-1 | 5 | `path`, `path` | <one or two lines> | – |

## Decisions to fold

| Surviving | Folded in | What they add | Task |
|---|---|---|---|

## Changes lines to drop

Per decision, the dates of the lines that record no real change of choice.

## Facts to move to their home

| Fact | Home | Also stated in | Task |
|---|---|---|---|

## Open questions

| Question | Action | Task |
|---|---|---|
| <id> · title | Re-present / Merge into <id> / Split / Confirm answered by <where> | T-nn |

## Readability

| File and section | What makes it heavy | Task |
|---|---|---|
| `path` · Section | <facts before context / id pile-up / starts cold / too dense> | T-nn |

## Outside docs/

| File | Stale reference or fact | Task |
|---|---|---|

## Figures and diagrams

| Asset | Action | Why | Task |
|---|---|---|---|

## Real issues found by the lead

Each one asked and answered (see answers.md), or still waiting.
```
