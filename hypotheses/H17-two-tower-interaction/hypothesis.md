---
id: H17
title: "A two-tower model with an interaction head is the real test of M7"
status: rejected          # proposed | validated | rejected | tested
tier: "B"
cost: "~4h to build, ~10 min GPU"
patch:
  model.name: "two_tower"
requires:
  - model.name
falsified_if: >
  n/a -- retired on 2026-12-01: the delivered dataset has three proteins,
  which makes this hypothesis degenerate. See "Why this was retired".
---
# H17 — A two-tower model with an interaction head is the real test of M7

**Claim.** Encoding aptamer and protein separately and combining them with a bilinear or cross-attention head captures pair-specific binding that a flat MLP on concatenated features cannot.

**Why it might be false.** Interaction heads need many distinct pairs to train; with few proteins the protein tower may just memorise identity.

**What we measure.** rho per axis vs H01 AND vs H12, to separate 'the architecture' from 'the sigmoid link'.

**Falsified if:** a proper interaction head still loses to H01 on unseen_aptamer -- then the premise, not the implementation, was wrong

## Why this was retired

> Retired **2026-12-01**, when the problem statement and dataset were released.

A two-tower model needs both towers to generalise. With three proteins, the protein tower is an embedding over three categories, which is a lookup table with extra steps and no capacity to generalise to a fourth. The architecture degenerates into three per-protein heads with a shared RNA encoder.

That degenerate form is worth building, so it was rewritten as **H30** — explicit shared site quality `q(site)` plus a per-protein residual `r(site, protein)`, fitted additively on the 6,003 fully crossed sites, interpretable, and two hours rather than four. The prep docs' "M7 two-tower" was designed for a dataset with many proteins on both sides. That dataset is not this one.

## Status

`rejected` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
