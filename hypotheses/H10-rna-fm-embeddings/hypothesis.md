---
id: H10
title: "RNA-FM specifically: does the original RNA language model transfer?"
status: validated          # proposed | validated | rejected | tested
tier: "A"
cost: "~2 min GPU for 9,850 seqs, then cached"
patch:
  features.rna_embedding: rnafm
requires:
  - features.rna_embedding
falsified_if: >
  the paired-bootstrap CI for the gain over H24 contains 0 on every axis
---
# H10 — RNA-FM specifically: does the original RNA language model transfer?

**Claim.** RNA-FM embeddings of the site improve prediction over hand-built features. Kept as a single named arm because it is the model the organisers list first and the one with the clearest licence position.

**Why it might be false.** RNA-FM was pretrained on ncRNA and mRNA hundreds of bases long. A 20-nt input gives it almost no context, and these sequences were designed rather than selected, so there is no conservation signal to recover.

**What we measure.** Against **H24** (anatomy features), not against H01 — an embedding that only beats bag-of-k-mers has not demonstrated that it brought anything in from outside.

**Falsified if:** the paired-bootstrap CI for the gain over H24 contains 0 on every axis

## Revised on the reveal

> Rewritten **2026-12-01**, when the problem statement and dataset landed. Status reset from `tested` to `validated`: the recorded result was on synthetic k-mer-additive data and is void. Scope narrowed — **H35** now owns the question "which RNA language model, and from which layer", comparing RNA-FM against RiNALMo and RibonanzaNet. H10 is the single-model arm inside that comparison. Cost dropped from ~10 min to ~2 min: 9,850 unique sequences of ≤27 nt, not 50,000 of ~80 nt.

## Status

`validated` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
