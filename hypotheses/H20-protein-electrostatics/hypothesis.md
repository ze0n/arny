---
id: H20
title: "Electrostatics on a predicted protein structure"
status: rejected          # proposed | validated | rejected | tested
tier: "B"
cost: "~min/protein + build"
patch:
  features.protein_electrostatics: true
requires:
  - features.protein_electrostatics
falsified_if: >
  n/a -- retired on 2026-12-01: the delivered dataset has three proteins,
  which makes this hypothesis degenerate. See "Why this was retired".
---
# H20 — Electrostatics on a predicted protein structure

**Claim.** Poisson-Boltzmann surface potential on a predicted monomer structure beats aggregate charge, because RNA binding is electrostatically driven.

**Why it might be false.** Predicted structures may be poor for these proteins, and the signal may collapse to net charge anyway.

**What we measure.** H01 vs H01+electrostatics, with net charge included in both so the gain is genuinely from surface distribution.

**Falsified if:** surface electrostatics add nothing over bulk charge, i.e. net charge was already enough

## Why this was retired

> Retired **2026-12-01**, when the problem statement and dataset were released.

Surface electrostatics of three proteins is three numbers, collinear with the `rbp` one-hot. There is nothing to fit and nothing to validate.

The electrostatic reasoning itself was not wrong, it was pointed at the wrong side of the interaction. On a library of 9,850 RNA variants against three fixed proteins, the varying quantity is the **RNA's** presented shape and accessibility, which is **H24** (anatomy) and **H35** (RibonanzaNet reactivity as a measured accessibility proxy).

## Status

`rejected` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
