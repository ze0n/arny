---
id: H20
title: "Electrostatics on a predicted protein structure"
status: not_applicable
tier: "B"
cost: "~min/protein + build"
patch:
  features.protein_electrostatics: true
requires:
  - features.protein_electrostatics
falsified_if: >
  surface electrostatics add nothing over bulk charge, i.e. net charge was already enough
---

> **2026-12-01, real data.** Three proteins. Any protein-side descriptor is a 3-level categorical a GBDT memorises; it cannot be shown to generalise. See the leave-one-protein-out ablation: dropping the protein one-hot entirely changes ->MS2 transfer by 0.0009.
# H20 — Electrostatics on a predicted protein structure

**Claim.** Poisson-Boltzmann surface potential on a predicted monomer structure beats aggregate charge, because RNA binding is electrostatically driven.

**Why it might be false.** Predicted structures may be poor for these proteins, and the signal may collapse to net charge anyway.

**What we measure.** H01 vs H01+electrostatics, with net charge included in both so the gain is genuinely from surface distribution.

**Falsified if:** surface electrostatics add nothing over bulk charge, i.e. net charge was already enough

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
