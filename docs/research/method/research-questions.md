# Research questions

The setting this thesis studies, the question it asks about it, and the sub-questions that lead to the answer.

## The setting

An industrial plant is monitored by sensors. A model forecasts their values, or flags anomalies in them, and must keep working as the plant changes: sensors age, get recalibrated, operating conditions shift. Periodically, the newly collected data arrives as a data dump, and the model has to be updated with it.

A solution has to respect what the deployment allows (the constraints) and be good at what the plant needs (the goals).

### The constraints

| Constraint | The question it asks |
|---|---|
| Raw data kept | How much past data can be stored? |
| Models stored | How many models can be stored? |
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
| Stable | Can an update make the model worse? |

## The main question

> When a time-series model must be kept up to date as data arrive, what does task arithmetic offer, why, and under which constraints is it the right choice?

## The sub-questions

A task vector is what a model learns from one data dump: its weights after fine-tuning on that data dump, minus its weights before.

1. Are the task vectors of different data dumps similar to each other, and how does that compare with images?
2. When several task vectors are added to the model, how strongly should each one be added?
3. Do the merging methods developed for images work better than plain task arithmetic?
4. How close does task arithmetic get to retraining on all the data?
5. Under which constraints is task arithmetic the best way to update the model?
6. Can choosing, weighting or removing task vectors help the model follow the changes in the plant?
7. Can the results be trusted?

For anomaly detection, two questions come first: is there room to improve on the original model at all, and can a merged model be tuned without labels?
