---
id: H39
title: "Folding thermodynamics as a term in the model, not a column in the table"
status: proposed          # proposed | validated | rejected | tested
tier: "B"
cost: "~2h build + minutes (CPU)"
patch:
  model.name: folding_gated
  features.rna_structure: true
requires:
  - model.name
  - features.rna_structure
falsified_if: >
  the explicit gate fits no better than the same partition-function quantities handed to a GBDT as plain features -- then thermodynamics belongs in the feature table after all, and H05 is the right home for it
---
# H39 — Folding thermodynamics as a term in the model, not a column in the table

**Claim.** Write the model as `rscore ≈ g(P_competent) · binding(site, protein)`, where `P_competent` is the probability mass the ViennaRNA ensemble places on folds carrying the binding-competent anatomy. A site that cannot hold its shape cannot be bound however good its loop, so folding should enter **multiplicatively as a gate**, not additively as a feature.

**Why it might be false.** These hairpins were designed to fold, and 388 distinct MFE structures over 9,850 sites with strongly negative free energies suggest most ensembles are dominated by one fold. If `P_competent` is near 1 almost everywhere, the gate is a constant and the structure is doing no gating at all.

**What we measure.** Three arms on identical folds: (a) partition-function quantities as GBDT features (H05), (b) the explicit multiplicative gate, (c) the gate with `P_competent` replaced by a fitted free parameter per site — which tests whether the *thermodynamics* matters or only the extra flexibility. Then the diagnostic that earns the slide: the distribution of `P_competent` among sites the model gets wrong. The hypothesis predicts the failures are floppy sites.

**Falsified if:** the explicit gate fits no better than the same partition-function quantities handed to a GBDT as plain features -- then thermodynamics belongs in the feature table after all, and H05 is the right home for it

**Judging criterion it serves.** **Insight** and the **Biophysics** direction — the problem statement's exact phrasing is "Folding thermodynamics can enter as a term in the model itself", which is a structural claim about the model, not a request for more features.

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
