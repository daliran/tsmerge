# Experiments

One doc per experiment of the [experiment plan](../experiment-plan.md), named `e<NNNN>-<slug>` like its runs ([ED-0032](../../../engineering/decisions/ED-0032-experiment-ids.md)). It is written before the experiment's first run, and its results are added when they arrive.

| Experiment | Question | Status |
|---|---|---|
| [e0001](e0001-references-and-headroom.md) | What do no update and full retraining score, and is there room between them? | ready to run once the code exists |

## Template

```markdown
# e<NNNN> — <name>

**In one sentence:** …

- **Plan:** link to its section of the experiment plan.
- **Answers:** …
- **Status:** …

## The runs

What runs, on which datasets, cuts and seeds, and what each run needs from earlier ones.

## What decides

Each decision the experiment takes, with its rule, fixed before the first run.

## Results

Tables made by the experiment's file, each linked to its runs.
```
