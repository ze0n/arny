---
id: H07
title: "On a 20-nucleotide site, a long k-mer is memorisation"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  features.rna_kmer_k: [3, 4, 5]
requires:
  - features.rna_kmer_k
falsified_if: >
  k=5 gains on `random` AND holds that gain on `unseen_cluster` -- then it is a motif after all, and the memorisation worry was wrong
---
# H07 — On a 20-nucleotide site, a long k-mer is memorisation

**Claim.** Sites are 14–27 nt, so a 6-mer occurs at most 22 times per sequence and is very nearly a unique fingerprint of it. Extending k should therefore buy a large gain on a random split and lose it entirely on a cluster split. This hypothesis is now a **leakage probe**, not a feature search: the shape of the gain across axes is the result.

**Why it might be false.** MS2's loop has a genuine conserved sequence signature of about that length, so a 5-mer may capture a real motif for at least one of the three proteins. If so, the gain survives clustering — for MS2 and not for PP7, which would be a finding worth a slide.

**What we measure.** k ∈ {[3,4], [3,4,5], [3,4,5,6]} across all axes, per protein. Watch the *divergence* between `random` and `unseen_cluster`, not the level.

**Falsified if:** k=5 gains on `random` AND holds that gain on `unseen_cluster` -- then it is a motif after all, and the memorisation worry was wrong

## Revised on the reveal

> Rewritten **2026-12-01**, when the problem statement and dataset landed. Reframed and the k list capped at 5. Prep assumed ~80 nt SELEX aptamers, where a 6-mer is a motif; on a 20 nt designed hairpin it is closer to an identifier. The original falsification condition already anticipated this ("a gain on random with a LOSS on unseen_aptamer"), so the hypothesis has been inverted to make that outcome the *expected* one and test for it deliberately. Positional information now belongs to H24 instead.

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
