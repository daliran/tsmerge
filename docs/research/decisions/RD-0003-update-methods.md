# RD-0003 — The update methods and their forms

- **Status:** accepted
- **Date:** 2026-12-14
- **Decided by:** the author

## Context

This work compares ways of updating a model as data arrive in data dumps ([update methods](../method/update-methods.md)). Task arithmetic is the one under study: each data dump gives a task vector, and the task vectors are added to the original model. Many published methods change how they are added, for example by removing the conflicts between them ([interference reduction](../knowledge/learning/continual-learning/model-merging/interference-reduction.md)) or by adding them one at a time ([continual merging](../knowledge/learning/continual-learning/model-merging/continual-merging.md)). These are the **forms** of task arithmetic.

## Problem

Which forms to test.

- Testing every one costs compute, and a long list blurs the comparison.
- Testing only one leaves open whether another would change the answer.
- Some forms need what the setting doesn't allow: old data kept for the merge, training while merging, or a kind of layer the second architecture doesn't have.

## Options

- **A. Every published form.** Complete; but costly, and several can't run in the setting at all.
- **B. One or two forms per idea, among those that fit the setting.** Each idea is tested once and the comparison stays readable; the risk is missing a variant that would have done better.

## Decision

**B.** The forms used are listed in [update methods](../method/update-methods.md#task-arithmetic). Left out, each for a stated reason:

| Form | Why it is left out |
|---|---|
| Iso-C (Isotropic merging in Common subspace) | the same idea as TSV (Task Singular Vectors), which is kept |
| QOMM (Quasi-Orthogonal Model Merging) | it fine-tunes only the attention layers, which TimesNet doesn't have |
| ODE-M, which merges along a path given by an ordinary differential equation | it needs data kept for calibration while merging |
| TRM (Trajectory Regularized Merging) | it optimizes while merging, so it isn't training-free |
| BECAME as a whole (Bayesian continual learning with adaptive model merging) | it trains each data dump from the previous model, in two stages, which is not task arithmetic; only its coefficient is used |
| An adaptive pullback for sequential fine-tuning, with a Fisher-based coefficient | it overlaps with EWC (elastic weight consolidation), which is kept |

**Running-average fine-tuning is a method of its own,** not a form of sequential fine-tuning or of task arithmetic: it trains in a chain like the first and merges like the second, so placing it under either would hide half of what it does, and would break task arithmetic's rule that every task vector starts from the original model. It comes from a study of merging over time, where it was the best combination tested ([dziadzio2025how](../literature/dziadzio2025how.md)).

TSV and OPCM stay although they act only on weight matrices, which are a small part of TimesNet: they still apply to both architectures, and how little they change TimesNet is reported ([models](../method/models.md#which-weights-make-a-task-vector)).

One more choice of the same kind: **windowed fine-tuning starts from the original model,** not from scratch, so that it starts from the same model as the other methods.

## Consequences

- A form added later must say which new idea it brings, and that it fits the setting.
