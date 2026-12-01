---
id: H05
title: "Secondary structure gates binding"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "minutes (CPU)"
patch:
  features.rna_structure: true
requires:
  - features.rna_structure
falsified_if: >
  the paired-bootstrap CI for the gain contains 0 on every axis
---
# H05 — Secondary structure gates binding

**Claim.** Adding ViennaRNA thermodynamics (MFE, ensemble free energy, per-base unpaired probability) improves prediction.

**Why it might be false.** If the motif is accessible in nearly every aptamer, structure adds nothing and only costs compute.

**What we measure.** H01 vs H01+structure, paired bootstrap on shared test rows, all four axes.

**Falsified if:** the paired-bootstrap CI for the gain contains 0 on every axis

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
