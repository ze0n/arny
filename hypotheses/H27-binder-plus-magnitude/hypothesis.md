---
id: H27
title: "The label is two phenomena: classify the binder, then regress the strength"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "minutes"
patch:
  model.name: two_part
  loss.name: hurdle
requires:
  - model.name
  - loss.name
falsified_if: >
  the two-part model loses to plain L2 regression on both rho and binder AUC, i.e. the negative tail is ordinary noise after all
---
# H27 — The label is two phenomena: classify the binder, then regress the strength

**Claim.** `rscore` is not one quantity. Above ~3.5 it grades binding strength; far below zero it records a reporter that went *up* under induction, which is a different event. A classifier for "binds at all" plus a regressor on the binders beats one L2 fit over the whole range.

**Why it might be false.** The negative tail may be dose-response noise amplified by the log-likelihood-ratio construction, in which case it is heteroscedastic noise rather than a second mechanism, and a robust loss (H06) handles it more simply and more cheaply.

**What we measure.** Three models on identical folds: L2, rank loss, and hurdle (logistic on `rscore > 3.5` × regression on the positives). Report ρ over all rows, ρ within binders, and binder AUC. A model can win the third and lose the first.

**Falsified if:** the two-part model loses to plain L2 regression on both rho and binder AUC, i.e. the negative tail is ordinary noise after all

**Judging criterion it serves.** **Insight** — it asks what the label *is*, which is upstream of every architecture choice we make after it.

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
