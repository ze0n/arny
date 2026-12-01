---
id: H10
title: "A pretrained RNA language model beats k-mers"
status: tested          # proposed | validated | rejected | tested
tier: "A"
cost: "~10 min GPU for 50k seqs, then cached"
patch:
  features.rna_embedding: "multimolecule/rnafm"
requires:
  - features.rna_embedding
falsified_if: >
  the paired-bootstrap CI for the gain contains 0
---
# H10 — A pretrained RNA language model beats k-mers

**Claim.** Frozen RNA-FM embeddings carry structural and evolutionary information that raw k-mer counts cannot.

**Why it might be false.** RNA-FM was pretrained on natural RNA; SELEX aptamers are synthetic random-library survivors and may be out of distribution.

**What we measure.** H01 vs H01 with mean-pooled RNA-FM embeddings appended. Paired bootstrap.

**Falsified if:** the paired-bootstrap CI for the gain contains 0

## Status

`tested` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
