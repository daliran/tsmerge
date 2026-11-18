# Assets of the drift docs

The figures shown in the drift docs of this folder, all drawn by [make_figures.py](make_figures.py) (how to run it: [the knowledge README](../../README.md#figures)). They are synthetic and illustrative.

| Figure | What it shows | Shown in |
|---|---|---|
| kinds-of-shift.png | Two classes split by a line, before and after three kinds of shift: covariate shift moves the points, label shift makes one class rarer, concept drift moves the line | [distribution-shift.md](../distribution-shift.md) |
| shift-images.png | The three kinds of shift on labeled images for "is there a house?": photos to drawings (covariate shift), houses becoming rare (label shift), a shed relabeled as a house (concept drift) | [distribution-shift.md](../distribution-shift.md) |
| drift-types.png | A monitored quantity moving from an old to a new concept in four ways, each with an example: sudden (a new product), gradual (new kinds of spam), incremental (a camera lens wearing out), recurring (the Christmas season) | [kinds-of-drift.md](../kinds-of-drift.md) |
| drift-types-images.png | The four shapes of drift on small synthetic images of a house: a replaced camera (sudden), drawings among photos (gradual), a wearing lens (incremental), snow and grass by season (recurring) | [kinds-of-drift.md](../kinds-of-drift.md) |
| drift-types-shopping.png | The four shapes of drift on a shop's sales shares over eight quarters: a new gadget launched (sudden), alternating quarters (gradual), a growing share (incremental), Christmas decorations each year (recurring) | [kinds-of-drift.md](../kinds-of-drift.md) |
| error-based-detection.png | Watching a model's error rate: the rate so far, a warning level and a drift level; the true rate jumps from 10% to 30% at item 600, the warning comes at 690, the drift alarm at 930 | [drift-detection.md](../drift-detection.md) |
| responses-simulation.png | A toy comparison of four responses to a drift that comes back (A, B, A): do nothing, retrain on recent data, retrain on all data, keep one model per period; the error of each on every period | [responding-to-drift.md](../responding-to-drift.md) |
| drift-detection.png | A monitored quantity (a feature's average or a model's error rate) whose level rises at one point, a fixed reference window and a sliding recent window, and the difference of their means crossing an alarm threshold some time after the change | [drift-detection.md](../drift-detection.md) |
