---
id: H32
title: "Report every score against the replicate-derived ceiling, and weight rows by their noise"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "minutes"
patch:
  eval.attenuation_correct: true
  data.row_weights: replicate_precision
requires:
  - eval.attenuation_correct
  - data.row_weights
falsified_if: >
  noise weighting changes rho by less than the seed noise AND the attenuation-corrected ceiling is indistinguishable from 1.0
---
# H32 — Report every score against the replicate-derived ceiling, and weight rows by their noise

**Claim.** Two things follow from the 55 replicate groups: a model predicting the truth perfectly would still score only ρ ≈ 0.87 against a single noisy measurement, so every number we report belongs on that scale; and the noise is heteroscedastic, so weighting rows by estimated precision should improve a fit.

**Why it might be false.** 55 groups over 155 rows is a thin basis for a noise model. The within-group sd cannot be extrapolated to the other 24,908 rows except through a fitted relationship that may not hold.

**What we measure.** (a) Recompute every reported ρ as a fraction of the 0.87 ceiling, carrying the ceiling's own CI — 0.616 to 0.851 on ρ, so the ceiling is itself uncertain. (b) Fit `sd ~ f(rscore, rbp, site_length)` on the 55 groups, use `1/sd²` as sample weights, measure the gain.

**Falsified if:** noise weighting changes rho by less than the seed noise AND the attenuation-corrected ceiling is indistinguishable from 1.0

**Judging criterion it serves.** **Scientific rigour** — "stated uncertainty" is in criterion (iii), and the problem statement hands us the noise floor as a named deliverable: "55 sites measured two or more times, which is your noise floor."

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
