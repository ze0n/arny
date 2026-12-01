---
id: H09
title: "Plate position predicts brightness (a gain here is bad news)"
status: not_applicable
tier: "A"
cost: "seconds"
patch:
  features.plate_features: true
requires:
  - features.plate_features
falsified_if: >
  NO gain -- which is the GOOD outcome: it means the assay has no positional batch effect
---

> **2026-12-01, real data.** No plate/well columns exist. The assay is FACS sorting into eight mCherry bins at six inducer concentrations, not a plate layout, so there is no plate artifact to ablate. The analogous batch covariate is `suffix` (T / none / CT), which is in the base config.
# H09 — Plate position predicts brightness (a gain here is bad news)

**Claim.** Adding plate and well coordinates improves prediction, which would mean a batch artifact is confounding the measurement.

**Why it might be false.** A well-randomised assay should show nothing here.

**What we measure.** H01 vs H01+plate_features. Read the sign the other way round: a gain is a problem, not a win.

**Falsified if:** NO gain -- which is the GOOD outcome: it means the assay has no positional batch effect

## Status

`tested` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
