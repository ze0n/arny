---
id: H21
title: "An RBM scores and generates aptamers"
status: proposed          # proposed | validated | rejected | tested
tier: "B"
cost: "1-2 CPU-hours + build"
patch:
  model.name: "rbm"
requires:
  - model.name
falsified_if: >
  the RBM scores worse than H01 AND its generated sequences are not distinguishable from random
---
# H21 — An RBM scores and generates aptamers

**Claim.** A restricted Boltzmann machine on the aptamer side works as both scorer and generator, with weights readable as motif logos and position couplings.

**Why it might be false.** An energy-based model on one side only cannot represent pair-specific binding at all.

**What we measure.** rho as a scorer, plus a qualitative panel of generated sequences and their predicted brightness.

**Falsified if:** the RBM scores worse than H01 AND its generated sequences are not distinguishable from random

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
