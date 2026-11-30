---
id: H04
title: "A linear model is enough: the landscape is additive"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  model.name: "ridge"
requires:
  - model.name
falsified_if: >
  ridge loses to gbdt by more than 0.03 rho -- the landscape has real interactions
---
# H04 — A linear model is enough: the landscape is additive

**Claim.** Ridge regression on the same features matches gradient boosting, meaning effects add up rather than interact.

**Why it might be false.** Binding is a physical contact problem; motifs should combine non-additively.

**What we measure.** Paired bootstrap of ridge vs gbdt on identical folds.

**Falsified if:** ridge loses to gbdt by more than 0.03 rho -- the landscape has real interactions

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
