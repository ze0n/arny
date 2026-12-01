---
id: H22
title: "Co-folded structure contacts as features"
status: rejected          # proposed | validated | rejected | tested
tier: "C"
cost: "tens of GPU-hours"
patch:
  features.structure_contacts: true
requires:
  - features.structure_contacts
falsified_if: >
  n/a -- rejected on cost before testing
---

> **2026-12-01, real data.** Already rejected. Note additionally that `features.structure_contacts` never existed and the dataset ships a dot-bracket structure per row, parsed by arny/anatomy.py.
# H22 — Co-folded structure contacts as features

**Claim.** Co-folding each protein-RNA pair with Boltz and extracting interface contacts, ipTM and buried surface would give physically grounded features.

**Why it might be false.** Tens of GPU-hours for a feature pipeline we cannot afford, on a GTX 1080, during a 20-hour event.

**What we measure.** Not measured. Rejected on budget.

**Falsified if:** n/a -- rejected on cost before testing

## Status

`rejected` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
