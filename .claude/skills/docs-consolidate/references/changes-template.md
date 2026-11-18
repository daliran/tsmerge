# Changes template

Each agent writes `changes/<instance>.md` in the "Agent log" shape. At the end, the coordinator merges them into `changes.md` in the "Run summary" shape.

## Agent log

```markdown
# Changes: <instance> (<role>)

## Files

| File | Task | What changed |
|---|---|---|
| `path` | T-nn | <one or two lines: restructured, facts moved in or out, context added, links added> |

## Decisions folded

| Surviving | Folded (retired ids) |
|---|---|

## Changes lines

<count> lines dropped, in <decision ids>.

## Open questions

| Question | Action |
|---|---|
| <id> | Re-presented / Merged into <id> / Split into <id> / Cleared into <decision id or doc> / Created from answer <question> |

## Figures and diagrams

| Asset | Action |
|---|---|

## Answers applied

| Question | Answer | Written in |
|---|---|---|

## Created, renamed or deleted

- `old path` → `new path` (or created, deleted)

## Mentions left in files the skill may not write

- `path:line`: <what it points to, and what it should point to now>
```

## Run summary

```markdown
# Consolidation changes, <YYYY-MM-DD>

**Plan:** plan.md · **Run:** full / incremental from <base hash> · **Commit before:** <hash and subject> · **Committed:** no

## Summary

| | Count |
|---|---|
| Files changed / created / deleted | n / n / n |
| Decisions folded / retired ids | n / n |
| Changes lines dropped | n |
| Open questions re-presented / merged / split / cleared / created | n / n / n / n / n |
| Figures and diagrams created / updated / deleted | n / n / n |
| Questions asked | n |

Checks: <pass, or what fails>. Left over: <none, or the count, carried in the state file>.

## Retired ids

| Id | Folded into |
|---|---|

## Answers

| Question | Answer | Became |
|---|---|---|

## Mentions left in files the skill may not write

<one line each, or none>

## Per agent

<the agent logs, in order, with their headings one level down>
```
