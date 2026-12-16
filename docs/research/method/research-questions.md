# Research questions

The setting this thesis studies, the question it asks about it, and the sub-questions that lead to the answer.

## The setting

An industrial plant is monitored by sensors. A model forecasts their values, or flags anomalies in them, and must keep working as the plant changes: sensors age, get recalibrated, operating conditions shift. A first model, the original model, is trained on the data collected so far and put to work. Periodically, the newly collected data arrives as a data dump, and the model has to be updated with it.

The plant is one example: the same setting applies to any system monitored by sensors whose behavior changes over time.

A solution has to respect what the deployment allows (the constraints) and be good at what the plant needs (the goals).

### The constraints

| Constraint | The question it asks |
|---|---|
| Raw data kept | How much past data can be stored? |
| Models stored | How many models can be stored? Here a model is often larger than the data it learned from ([raw data against task vectors](data-against-task-vectors.md)) |
| Models served | How many models can be running at prediction time? |
| Compute per update | How much computation can each update use? |
| Labels | Are anomalies labeled, and how many? |
| Condition known | Can we tell which operating condition an input comes from? |

### The goals

Which data the model must work well on:

| Goal | The question it asks |
|---|---|
| All | Does the model still work well on all the data seen so far? |
| Recent | Does the model work well on the most recent data? |
| Future | Does the model work well on the data that arrives next? |

What updates must guarantee:

| Requirement | The question it asks |
|---|---|
| Reversible | Can the effect of one data dump be undone later? |
| Stable | Is the model at least as good after every update as before it? |

## The main question

> When a time-series model must be kept up to date as data arrive, what does task arithmetic offer, why, and under which constraints is it the right choice?

## The sub-questions

A task vector is what the original model learns from one data dump: the weights of the original model fine-tuned on that data dump, minus the weights of the original model.

1. Are the task vectors of different data dumps similar to each other, and how does that compare with images?
2. When several task vectors are added to the model, how strongly should each one be added?
3. Do the merging methods developed for images work better than plain task arithmetic?
4. How close does task arithmetic get to retraining on all the data?
5. Does it matter how often the model is updated, that is, how large each data dump is?
6. When should a new original model be trained instead of adding more task vectors?
7. Can choosing, weighting or removing task vectors help the model follow the changes in the plant?
8. Is one merged model better than keeping one task vector per data dump and choosing among them for each input?
9. Under which constraints is task arithmetic the best way to update the model? The deployments it is judged in are the [scenarios](scenarios.md).
10. Do the answers depend on the model architecture?
11. Can the results be trusted?

For anomaly detection, two questions come first: is there room to improve on the original model at all, and can a merged model be tuned without labels?
