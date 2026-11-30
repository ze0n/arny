---
id: H12
title: "Model the circuit's saturation instead of deleting it"
status: tested          # proposed | validated | rejected | tested
tier: "A"
cost: "~1 min GPU"
patch:
  model.name: "latent_affinity"
requires:
  - model.name
falsified_if: >
  it loses to H01 on rho AND fails to recover the known floor/ceiling of the assay
---
# H12 — Model the circuit's saturation instead of deleting it

**Claim.** Brightness = B_max - (B_max-B_min)*sigmoid(k*(score-theta)) with learned bounds handles censoring by model shape, and the latent score is an interpretable affinity scale.

**Why it might be false.** The extra structure costs capacity, and a flat MLP on concatenated features has no interaction head to justify it.

**What we measure.** rho per axis vs H01, PLUS whether the fitted b_min/b_max match the assay's real floor and ceiling.

**Falsified if:** it loses to H01 on rho AND fails to recover the known floor/ceiling of the assay

## Status

`tested` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
