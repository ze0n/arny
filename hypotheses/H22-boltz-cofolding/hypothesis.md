---
id: H22
title: "Co-fold a handful of pairs for interpretation, not for features"
status: proposed          # proposed | validated | rejected | tested
tier: "C"
cost: "~2-4 GPU-hours for ~30 pairs"
patch:
  features.structure_contacts: false
  report.cofold_panel: true
requires:
  - report.cofold_panel
falsified_if: >
  co-folds of the three wild-type complexes do not reproduce the known anatomy contacts, in which case the predictions are not trustworthy enough to interpret anything with
---
# H22 — Co-fold a handful of pairs for interpretation, not for features

**Claim.** Co-folding is not affordable as a feature pipeline, but it is affordable for **about thirty chosen pairs**: the three wild-type complexes as positive controls, the two known cross-binders, the strongest and weakest variants of each protein, and our H34 design candidates. Used to *explain* the model's anatomy findings in 3D, not to feed it.

**Why it might be false.** Co-folding models remain weak on protein–RNA — the problem statement opens by saying so, and Boltz-2's RNA performance on a 20-nt hairpin against a coat protein is unvalidated. Pretty pictures of wrong structures would actively damage the rigour score.

**What we measure.** Validate first on the three wild-type complexes, where the binding anatomy is published and crystal structures exist. Only if those reproduce do the variant and design co-folds get shown — and then with the confidence metrics stated as confidence, never as affinity.

**Falsified if:** co-folds of the three wild-type complexes do not reproduce the known anatomy contacts, in which case the predictions are not trustworthy enough to interpret anything with

## Revised on the reveal

> Rewritten **2026-12-01**, when the problem statement and dataset landed. **Un-rejected, with a different purpose.** It was rejected at "tens of GPU-hours" for a 25,063-row feature pipeline. The reveal changes the arithmetic: three proteins and 14–27 nt RNA, Boltz-2 named on the organisers' own resource list with MIT weights, AWS credits, and **interpretability and 3D visualisation listed as a scored path** with VR gear on site. Thirty pairs is affordable; 25,063 was not. The patch now explicitly keeps `features.structure_contacts` **off** — this produces figures, not features.

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
