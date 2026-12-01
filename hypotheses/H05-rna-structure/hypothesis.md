---
id: H05
title: "Thermodynamics beyond the supplied MFE"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "minutes (CPU)"
patch:
  features.rna_structure: true
requires:
  - features.rna_structure
falsified_if: >
  ensemble features add nothing over the supplied `mfe` and `structure` columns on any axis -- the one number we were given was all the thermodynamics this library contains
---
# H05 — Thermodynamics beyond the supplied MFE

**Claim.** ViennaRNA quantities that the dataset does *not* supply — ensemble free energy, ensemble diversity, per-position unpaired probability, windowed accessibility of the loop — improve prediction over the single `mfe` value and the single MFE dot-bracket that are already in the file.

**Why it might be false.** `mfe` alone already reaches ρ = −0.31 against `rscore` for PP7, and only 388 distinct MFE structures exist across 9,850 sites. The ensemble around such a short, strongly designed hairpin may be nearly degenerate, in which case ensemble diversity is a constant.

**What we measure.** H26 (trivial, which already holds `mfe`) versus H26 + ensemble features, paired bootstrap, all axes. **Not** against a baseline that lacks `mfe` — that comparison would credit ViennaRNA with information the organisers handed us.

**Falsified if:** ensemble features add nothing over the supplied `mfe` and `structure` columns on any axis -- the one number we were given was all the thermodynamics this library contains

## Revised on the reveal

> Rewritten **2026-12-01**, when the problem statement and dataset landed. The original claim was "adding ViennaRNA features improves prediction". That is no longer a hypothesis: `structure` (dot-bracket) and `mfe` ship **in `interactions.csv`**, and `mfe` is the single strongest column in the file. What is left to test is the *ensemble* — the part ViennaRNA computes and the dataset does not include. The sequences are also 14–27 nt rather than the ~80 nt assumed in prep, so folding is milliseconds and the whole feature set caches over 9,850 unique sequences.

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
