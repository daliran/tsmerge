# ED-0016 — Engineering docs split by concern; questions end as decisions or docs

- **Status:** accepted
- **Date:** 2026-11-02
- **Decided by:** the author

## Problem

- The first engineering docs mixed reference facts, one-time setup, daily how-to and contribution rules: hard to find things, and the same fact ended up in several places.
- Open points and resolved ones were tracked in different ways (a review record, questions, decisions), duplicating information.
- Decisions taken in conversation were lost unless written down.

## Options

- **A. One file per concern, plus decisions and questions with a clear lifecycle.**
- **B. Fewer, larger files** (e.g. one "compute" doc): fewer files, but mixed concerns.

## Decision

Option A:

- **One file per concern,** so each fact has an obvious home; the files and their concerns are listed in the [engineering README](../README.md#contents). How a change gets in stays in the root [CONTRIBUTING.md](../../../CONTRIBUTING.md), where GitHub finds it.
- **The goal is zero open questions:** an answered question becomes a decision or part of a doc, and its file is deleted. Ids are never reused.
- **No separate review records:** a review's open points become questions; its solved points become decisions or docs.
- **The root README stays minimal:** it links to these files.
- **Docs are the reference, decisions the rationale:** every operational fact lives in a doc; decisions explain why, and docs link to them.

## Consequences

- Each fact has one home; other files link to it.
- Decisions describe the present: they're updated in place when new information emerges or the choice changes, and deleted when they no longer hold ([decisions README](README.md)).

## Revisit if

- a file grows past what fits its concern, or two files keep needing the same edits.
