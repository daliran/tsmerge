# RD-0003 — The update methods and their forms

- **Status:** proposed
- **Date:** 2026-12-14
- **Decided by:** the author

## Problem

Task arithmetic has many published variants. Testing all of them costs compute and blurs the comparison; testing only one leaves open whether another would change the answer. Some also need what the setting doesn't allow, such as kept data or training while merging.

## Options

- **Every published variant:** complete, but costly, and several don't fit the setting.
- **One or two variants per idea, among those that fit the setting.**

## Decision

The second. The methods and forms used are in [update-methods.md](../method/update-methods.md). Left out:

- **Iso-C** (Isotropic merging in Common subspace): the same idea as TSV (Task Singular Vectors), which is kept.
- **QOMM** (Quasi-Orthogonal Model Merging): it fine-tunes only the attention layers, which TimesNet doesn't have.
- **ODE-M,** which merges along a path given by an ordinary differential equation: it needs data kept for calibration.
- **TRM** (Trajectory Regularized Merging): it optimizes while merging, so it isn't training-free.
- **BECAME as a whole** (Bayesian continual learning with adaptive model merging): it trains each data dump from the previous model, in two stages, which is not task arithmetic. Only its coefficient is used.
- **An adaptive pullback** for sequential fine-tuning, with a Fisher-based coefficient: it overlaps with EWC (elastic weight consolidation), which is kept.

Windowed fine-tuning fine-tunes the original model on the recent data dumps, rather than retraining from scratch, so that it starts from the same model as the other methods.

## Consequences

- A form added later must say which new idea it brings and that it fits the setting.
