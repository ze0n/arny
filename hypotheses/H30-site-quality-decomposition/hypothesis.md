---
id: H30
title: "Shared site quality plus a per-protein residual — the right two-tower for three proteins"
status: proposed          # proposed | validated | rejected | tested
tier: "B"
cost: "~2h build + minutes"
patch:
  model.name: site_plus_protein
requires:
  - model.name
falsified_if: >
  the decomposition fits no more variance than three independent per-protein models, i.e. there is no shared site-quality component worth sharing
---
# H30 — Shared site quality plus a per-protein residual — the right two-tower for three proteins

**Claim.** Model `rscore(site, protein) = q(site) + r(site, protein)`: a shared site-quality term fitted across all three proteins, plus a protein-specific residual. With 6,003 fully crossed sites the two components are separately identifiable, and the split tells us how much of recognition is generic foldedness versus specific grip.

**Why it might be false.** The cross-protein rank correlation on fully crossed sites is only 0.22–0.28, so the shared component may be small enough that three independent models are simpler and no worse.

**What we measure.** Variance decomposition on the 6,003 crossed sites: how much of `rscore` is explained by the site main effect, the protein main effect and the interaction. Then the predictive test: the decomposition versus three independent models versus one pooled model, on `unseen_site` and on `lopo_*`.

**Falsified if:** the decomposition fits no more variance than three independent per-protein models, i.e. there is no shared site-quality component worth sharing

**Judging criterion it serves.** **Insight** — it answers "how much of this is specificity at all?" with a number, and it gives the design side quest its objective function.

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
