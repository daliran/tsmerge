# RD-0006 — Per-window normalization on for both models, off as a variant

- **Status:** accepted
- **Date:** 2026-12-15
- **Decided by:** the author
- **Changes:** 2026-12-17: the anomaly-detection check moved from the experiments' own datasets to five unused SMD machines, because their test labels would otherwise choose a setting they later judge.
- **Answers:** question RQ-0001 (opened 2026-11-10), "Should the experiments normalize once, per window, or both?"

## Context

The data are normalized in two possible places ([normalization in time series](../knowledge/time-series/data-preparation/normalization.md)):

- **Once, before training:** each channel is standardized with a mean and a standard deviation learned on the base segment ([scaling](../method/protocol/scaling.md)). This is settled.
- **Again for every input window, inside the model:** each window is standardized by its own mean and standard deviation, and the model's output is transformed back. Many deep time-series models do this.

## Problem

Whether to add the second, per-window normalization.

- **It hides part of the drift:** a window whose level has drifted looks like any other once standardized, so the update methods face less of the change they are meant to handle.
- **In anomaly detection it can hide anomalies** that shift a whole window's level or spread, and can turn a reconstruction score into roughly the window's variance ([anon2026when](../literature/anon2026when.md), pp. 5–6).
- **TimesNet already does it:** the second architecture ([RD-0004](RD-0004-second-architecture.md)) normalizes every input window inside its model, for forecasting and anomaly detection, with no switch to turn it off (Time-Series-Library at commit `4e938a17`, `models/TimesNet.py`, lines 104–107 and 159–164).

## Options

- **A. Off for both models.** The methods meet the full drift; but TimesNet must be changed, so it no longer runs with its published settings.
- **B. On for TimesNet only.** TimesNet runs as published; but comparing the two architectures would mix two differences, the architecture and the normalization.
- **C. On for both models.** Common practice, and the same treatment for both architectures; part of the drift is hidden from the methods.
- **D. Every experiment run twice, on and off.** Shows how much every result depends on it; doubles the runs.

## Decision

**C, with a smaller version of D:**

- **Main runs: on for both models,** done the same way.
- **Off as a variant,** for the main model only, on the final comparisons: it shows how much the differences between methods depend on it, at a fraction of the cost of D. The variant is **tuned on its own,** with the same 12 combinations: with settings chosen for "on", "off" could look worse only because it wasn't tuned. This adds at most 5 GPU-hours. Each dataset's settings file keeps the two sets apart ([conventions](../../engineering/conventions.md#settings)).
- **Anomaly detection is checked first:** in [experiment 1](../method/experiment-plan.md#1-references-and-headroom), the original model is trained with and without per-window normalization, on five SMD (Server Machine Dataset) machines that no experiment uses ([which, and why](../method/experiments/e0001-references-and-headroom.md#the-machines-used-only-for-choices)); if it detects the labeled anomalies really better without it on most of them ([when a difference is real](../method/protocol/comparing.md)), anomaly detection runs without it, for both models. For TimesNet that means a version without its normalization steps, written in this work's own code.

## Consequences

- **The masked autoencoder gets the same per-window normalization as TimesNet.** Since it hides part of its window, which steps give the mean and standard deviation must be said:
  - **Forecasting: the 96 input steps only.** Statistics over the whole window of 120 would include the 24 steps to predict, and so tell the model their level: a leak of the future into every forecast.
  - **Anomaly detection: all 100 steps,** hidden ones included, as TimesNet does. Nothing is leaked from the future, since the whole window is known when it is scored; but the model does learn the level and spread of what it must fill in, which is stated with the results. With the visible steps only, 20 of 100, a channel that is flat there would be divided by almost nothing.
- Every result states whether per-window normalization was on.
- If anomaly detection runs without it, TimesNet runs without those steps too, and the results say so.
- RQ-0001 is closed.
