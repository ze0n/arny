---
id: H08
title: "Protein sequence adds over bulk physico-chemistry"
status: rejected          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  features.protein_kmer: true
requires:
  - features.protein_kmer
falsified_if: >
  n/a -- retired on 2026-12-01: the delivered dataset has three proteins,
  which makes this hypothesis degenerate. See "Why this was retired".
---
# H08 — Protein sequence adds over bulk physico-chemistry

**Claim.** Amino-acid 2-mers carry binding-relevant information beyond aggregate charge, hydrophobicity and length.

**Why it might be false.** With few distinct proteins, k-mer features are just a one-hot protein identity in disguise.

**What we measure.** H01 vs H01+protein_kmer, paired bootstrap, with the protein count reported alongside.

**Falsified if:** the CI for the gain contains 0, i.e. bulk charge/size already captures the protein side

## Why this was retired

> Retired **2026-12-01**, when the problem statement and dataset were released.

Three protein sequences. A k-mer vector over three sequences is a three-row lookup table, perfectly collinear with a one-hot on `rbp`, and it cannot add information on any split that keeps all three proteins in training.

Where a transferable protein representation *does* matter is leave-one-protein-out, and that is **H29**, where it appears as a named arm against the alternatives.

## Status

`rejected` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
