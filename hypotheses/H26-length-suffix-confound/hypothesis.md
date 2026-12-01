---
id: H26
title: "A length + suffix + mfe model is the baseline everything must beat"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  features.trivial_only: true
requires:
  - features.trivial_only
falsified_if: >
  the trivial model scores under rho = 0.15 on unseen_site, i.e. these three columns are not a serious confound
---
# H26 — A length + suffix + mfe model is the baseline everything must beat

**Claim.** Three columns that encode no sequence information — `site_length`, `suffix`, `mfe` — already deliver a large share of the achievable correlation. Every later claim about motifs, embeddings or biophysics must be measured as a gain *over this*, not over a mean predictor.

**Why it might be false.** `mfe` is itself a thermodynamic quantity, so one could argue a gain here is real biophysics rather than an artifact. Fine — then say so, and still use it as the floor.

**What we measure.** GBDT on exactly `{site_length, suffix, mfe, rbp}`. Run on the real data before anything else. Then every other hypothesis reports Δ against both H01 and H26.

**Falsified if:** the trivial model scores under rho = 0.15 on unseen_site, i.e. these three columns are not a serious confound

**Judging criterion it serves.** **Scientific rigour** — "real baselines" is named in criterion (iii), and a result resting on an absent baseline "will not win on the strength of the other three criteria".

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
