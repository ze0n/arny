---
id: H17
title: "A two-tower model with an interaction head is the real test of M7"
status: proposed          # proposed | validated | rejected | tested
tier: "B"
cost: "~4h to build, ~10 min GPU"
patch:
  model.name: "two_tower"
requires:
  - model.name
falsified_if: >
  a proper interaction head still loses to H01 on unseen_aptamer -- then the premise, not the implementation, was wrong
---
# H17 — A two-tower model with an interaction head is the real test of M7

**Claim.** Encoding aptamer and protein separately and combining them with a bilinear or cross-attention head captures pair-specific binding that a flat MLP on concatenated features cannot.

**Why it might be false.** Interaction heads need many distinct pairs to train; with few proteins the protein tower may just memorise identity.

**What we measure.** rho per axis vs H01 AND vs H12, to separate 'the architecture' from 'the sigmoid link'.

**Falsified if:** a proper interaction head still loses to H01 on unseen_aptamer -- then the premise, not the implementation, was wrong

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
