---
id: H09
title: "Plate position predicts brightness (a gain here is bad news)"
status: rejected          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  features.plate_features: true
requires:
  - features.plate_features
falsified_if: >
  n/a -- retired on 2026-12-01: the delivered dataset has three proteins,
  which makes this hypothesis degenerate. See "Why this was retired".
---
# H09 — Plate position predicts brightness (a gain here is bad news)

**Claim.** Adding plate and well coordinates improves prediction, which would mean a batch artifact is confounding the measurement.

**Why it might be false.** A well-randomised assay should show nothing here.

**What we measure.** H01 vs H01+plate_features. Read the sign the other way round: a gain is a problem, not a win.

**Falsified if:** NO gain -- which is the GOOD outcome: it means the assay has no positional batch effect

## Why this was retired

> Retired **2026-12-01**, when the problem statement and dataset were released.
> Its earlier `tested` result was on synthetic data and does not transfer.

There are no plate or well columns in the delivered file. `position` is the constant `d1` and `prefix` is the constant `C`; both are kept only for traceability, and the dataset README says so. The artifact this hypothesis was built to detect cannot be measured.

The real assay artifacts in this dataset are different and are now **H26**: `suffix` (a cloning leftover that moves the median `rscore` by 1.4) and `site_length` (ρ = 0.23 with the label). The spirit of this hypothesis — *look for the technical variable that predicts your label* — transferred; the specific variable did not.

## Status

`rejected` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
