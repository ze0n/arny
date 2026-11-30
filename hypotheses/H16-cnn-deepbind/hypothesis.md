---
id: H16
title: "A DeepBind-style CNN beats bag-of-k-mers"
status: proposed          # proposed | validated | rejected | tested
tier: "B"
cost: "~10 min GPU + ~2h to build"
patch:
  model.name: "cnn"
requires:
  - model.name
falsified_if: >
  the CNN does not beat H01 on unseen_aptamer after a fair tuning budget
---
# H16 — A DeepBind-style CNN beats bag-of-k-mers

**Claim.** Convolutional filters over one-hot sequence learn position-aware motifs that order-free k-mer counts cannot.

**Why it might be false.** CNNs need thousands of examples; on a small library a GBDT on k-mers usually wins.

**What we measure.** rho per axis vs H01, with filter visualisations as the interpretability artifact.

**Falsified if:** the CNN does not beat H01 on unseen_aptamer after a fair tuning budget

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
