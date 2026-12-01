---
id: H36
title: "Distance from the wild type does not predict, but it defines the hardest split"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  split.axis: outer_shell
requires:
  - split.axis
falsified_if: >
  training on the inner shell predicts the outer shell as well as a random split does, i.e. mutational distance is not a generalisation axis in this library
---
# H36 — Distance from the wild type does not predict, but it defines the hardest split

**Claim.** Edit distance to the wild type is almost useless as a *feature* — measured ρ of 0.064 (PP7), −0.123 (MS2), 0.066 (Qβ) against `rscore` — but it is a strong *split* axis: train on the 18% of rows within 4 mutations of a wild type and predict the outer 82%.

**Why it might be false.** The outer shell holds 82% of the rows, so the inner shell may simply be too small a training set, and a drop would measure sample size rather than distribution shift. The reverse direction controls for that.

**What we measure.** Both directions, and the reverse is the important one. Inner→outer conflates shift with sample size; outer→inner has ample training data and a genuine shift. Report both, with the training-set sizes printed next to them.

**Falsified if:** training on the inner shell predicts the outer shell as well as a random split does, i.e. mutational distance is not a generalisation axis in this library

**Judging criterion it serves.** **Generalisation** — the problem statement names it: "Split by site, or by sequence cluster, or by distance from the wild type." The dataset README adds that "holding out the outer shell is a real generalisation test."

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
