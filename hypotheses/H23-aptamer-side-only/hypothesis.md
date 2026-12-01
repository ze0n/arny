---
id: H23
title: "The aptamer side alone explains most of the signal"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  features.protein_physchem: false
  features.protein_kmer: false
  features.rna_kmer: true
  features.rna_physchem: true
requires:
  - features.protein_physchem
  - features.rna_kmer
falsified_if: >
  rho < 0.3 on random -- the aptamer alone explains little, so the signal is protein-driven or pair-specific
---
# H23 — The aptamer side alone explains most of the signal

**Claim.** A model that sees ONLY the aptamer, with every protein feature switched off, already reaches most of the baseline's correlation.

**Why it might be false.** A given aptamer should behave differently against different proteins; if it does not, the library may contain generally-sticky sequences rather than specific binders.

**What we measure.** rho per axis with all protein features off. The mirror of H03; read both against H01.

**Falsified if:** rho < 0.3 on random -- the aptamer alone explains little, so the signal is protein-driven or pair-specific

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
