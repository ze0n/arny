---
id: H11
title: "A protein language model helps on the protein side"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "~minutes GPU, then cached"
patch:
  features.protein_embedding: "facebook/esm2_t12_35M_UR50D"
requires:
  - features.protein_embedding
falsified_if: >
  the CI contains 0, or the gain appears only on random and not on unseen_protein
---
# H11 — A protein language model helps on the protein side

**Claim.** ESM-2 embeddings describe the protein better than bulk physico-chemistry and transfer to unseen proteins.

**Why it might be false.** With few distinct proteins this is another identity encoding, and ESM-2 is trained for structure, not RNA binding.

**What we measure.** H01 vs H01+ESM-2, per axis, with the unseen_protein axis as the real test.

**Falsified if:** the CI contains 0, or the gain appears only on random and not on unseen_protein

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
