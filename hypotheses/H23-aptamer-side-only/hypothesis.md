---
id: H23
title: "The site alone explains most of the signal"
status: validated          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  features.protein_physchem: false
  features.protein_kmer: false
  features.rbp_onehot: false
requires:
  - features.rbp_onehot
falsified_if: >
  rho drops by more than half when protein identity is withheld -- the interaction is strongly protein-specific and a site-only model is not a serious baseline
---
# H23 — The site alone explains most of the signal

**Claim.** A model that never learns which protein it is predicting for — site features only, `rbp` withheld — captures a large share of the achievable correlation, because a well-formed accessible hairpin is somewhat good for all three. The gap between this and the full model is the specificity budget.

**Why it might be false.** Cross-protein rank correlation among the 6,003 fully crossed sites is only 0.22–0.28, so the shared component is modest and a site-only model may fall well short.

**What we measure.** Site-only versus full, all axes, plus per-protein ρ. This is the **baseline for H29's leave-one-protein-out**: a site-only model needs no protein representation at all and so transfers to a held-out protein for free. Anything claiming protein transfer must beat it.

**Falsified if:** rho drops by more than half when protein identity is withheld -- the interaction is strongly protein-specific and a site-only model is not a serious baseline

## Revised on the reveal

> Rewritten **2026-12-01**, when the problem statement and dataset landed. Promoted from `proposed` to `validated` and reframed as a load-bearing baseline rather than a variance-decomposition curiosity. With three proteins it is the honest null for every unseen-protein claim we might make, and the quantity it isolates — generic site quality — is exactly the `q(site)` term **H30** fits explicitly. Patch extended to withhold the `rbp` one-hot, which the original (written for a dataset with many protein sequences) did not have to think about.

## Status

`validated` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
