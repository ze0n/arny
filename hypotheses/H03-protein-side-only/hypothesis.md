---
id: H03
title: "The protein side alone explains most of the signal"
status: rejected          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  features.rna_kmer: false
  features.rna_physchem: false
  features.rna_structure: false
  features.protein_physchem: true
requires:
  - features.rna_kmer
  - features.protein_physchem
falsified_if: >
  n/a -- retired on 2026-12-01: the delivered dataset has three proteins,
  which makes this hypothesis degenerate. See "Why this was retired".
---
# H03 — The protein side alone explains most of the signal

**Claim.** A model that sees ONLY the protein, with every aptamer feature switched off, already reaches most of the baseline's correlation.

**Why it might be false.** If binding is genuinely pair-specific, knowing the protein and nothing about the aptamer should predict very little.

**What we measure.** rho per axis with all RNA features off. Compare to H01 (both sides) and H23 (aptamer only). The three numbers decompose the variance.

**Falsified if:** rho < 0.3 on the random split -- the protein side alone explains little, and the aptamer carries the signal

## Why this was retired

> Retired **2026-12-01**, when the problem statement and dataset were released.

The dataset has **three proteins**. "Protein features only" is therefore a model with three distinct inputs, and it can do nothing but predict each protein's own mean `rscore`. That is a useful number — MS2 −4.13, PP7 −6.98, Qβ −14.46 — but it is a one-line baseline, not a hypothesis, and it is reported by **H26** and **H28** as a matter of course.

The question this was written to ask — *does the protein side carry independent signal?* — is now asked properly by **H29** (leave one protein out) and **H30** (shared site quality versus per-protein residual).

## Status

`rejected` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
