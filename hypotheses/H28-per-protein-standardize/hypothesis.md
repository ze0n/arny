---
id: H28
title: "Pool the three proteins only after per-protein standardisation"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  data.y_transform: zscore_per_protein
requires:
  - data.y_transform
falsified_if: >
  per-protein standardisation changes pooled rho by less than the seed noise AND does not change the per-protein rho ordering
---
# H28 — Pool the three proteins only after per-protein standardisation

**Claim.** The three proteins' labels are on different scales — Qβ's `rscore` has sd 33, MS2's 10. Pooling them raw makes a single model mostly a Qβ model. Standardising within protein before fitting improves the two minority scales without hurting Qβ.

**Why it might be false.** The scale difference may be real signal: Qβ genuinely has 1,404 binders to MS2's 683, and flattening the scales could erase a true difference in dynamic range.

**What we measure.** Pooled ρ *and* the three per-protein ρ values, raw versus standardised, identical folds. The headline is whether MS2 — the scarcest binder class — improves.

**Falsified if:** per-protein standardisation changes pooled rho by less than the seed noise AND does not change the per-protein rho ordering

**Judging criterion it serves.** **Scientific rigour** — a pooled metric that is secretly one protein's metric is a reporting error, and criterion (ii) asks specifically about holding a protein out.

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
