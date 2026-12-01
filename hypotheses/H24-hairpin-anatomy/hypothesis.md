---
id: H24
title: "Hairpin anatomy, not sequence, carries specificity"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "minutes (CPU)"
patch:
  features.rna_anatomy: true
requires:
  - features.rna_anatomy
falsified_if: >
  anatomy features add nothing over the supplied mfe + k-mers on any axis, i.e. the dot-bracket's coarse shape was already enough
---
# H24 — Hairpin anatomy, not sequence, carries specificity

**Claim.** Parsing the supplied dot-bracket into the four elements the biology actually names — lower stem, bulge, upper stem, loop — and featurising each one separately (length, sequence, GC content, pair identity by distance from the loop) beats bag-of-k-mers and beats a single global `mfe`.

**Why it might be false.** Only 388 distinct structures exist and the top five cover ~55% of rows, so anatomy may be almost a function of `site_length`, which a GBDT already has. Then this is a re-encoding, not new information.

**What we measure.** H01+mfe versus H01+mfe+anatomy, paired bootstrap on shared test rows, all axes. Then per-protein feature importance against the published anatomy table: PCP wants a 4+ bp upper stem and tolerates no bulge; MCP wants a 2 bp upper stem and *requires* the bulge. If the model recovers that split from data alone, that is the insight slide.

**Falsified if:** anatomy features add nothing over the supplied mfe + k-mers on any axis, i.e. the dot-bracket's coarse shape was already enough

**Judging criterion it serves.** **Insight** and the **Biophysics** direction — the problem statement names stem length, bulge size, loop composition and pair identity by distance from the loop, in those words.

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
