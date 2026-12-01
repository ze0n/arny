---
id: H07
title: "Longer k-mers capture the real motif"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds-minutes"
patch:
  features.rna_kmer_k: [3, 4, 5, 6]
requires:
  - features.rna_kmer_k
falsified_if: >
  no gain on random, OR a gain on random with a LOSS on unseen_aptamer (memorisation)
---
# H07 — Longer k-mers capture the real motif

**Claim.** Binding motifs are longer than 4 nt, so 5- and 6-mers should carry signal that 3- and 4-mers miss.

**Why it might be false.** 4^6 = 4096 features on a few thousand rows is mostly noise, and long k-mers are near-unique per sequence.

**What we measure.** rho per axis, with special attention to the random/unseen_aptamer divergence.

**Falsified if:** no gain on random, OR a gain on random with a LOSS on unseen_aptamer (memorisation)

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
