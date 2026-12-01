---
id: H13
title: "Dropping the unresolved rows beats keeping them"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  data.drop_unresolved: true
  data.winsorize: [-20, 50]
requires:
  - data.drop_unresolved
  - data.winsorize
falsified_if: >
  dropping or winsorising loses to keeping every row as-is, which would vindicate modelling the tail (H27) over deleting it
---
# H13 — Dropping the unresolved rows beats keeping them

**Claim.** Two surgical deletions help more than they cost: **winsorising** at [−20, 50], which is the clip the dataset README itself uses to compute its replicate correlation, and **dropping rows whose `rscore` sits within one replicate sd of the 3.5 binder threshold**, where 20% of repeat measurements disagree with each other about the call.

**Why it might be false.** The extreme negatives are structured by protein and design family (H27), so deleting them deletes a real phenomenon. And dropping near-threshold rows removes exactly the region a classifier most needs to learn the boundary from.

**What we measure.** Four arms: keep all, winsorise, drop-unresolved, both. Identical folds. Crucially, evaluate **on the full unmodified test set in every arm** — an arm that drops hard rows from test as well has simply made its own exam easier.

**Falsified if:** dropping or winsorising loses to keeping every row as-is, which would vindicate modelling the tail (H27) over deleting it

## Revised on the reveal

> Rewritten **2026-12-01**, when the problem statement and dataset landed. Retargeted. "Censored" assumed a readout pinned at an instrument floor and ceiling; `rscore` has neither. What this dataset actually has is a **heavy unbounded negative tail** (13.5% of rows below −20, minimum −249) and a **threshold region of genuinely unresolved measurements** (11 of 55 replicate pairs disagree on the binder call at 3.5). Those are the two deletions worth testing, and the second one is only definable because the replicate groups exist.

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
