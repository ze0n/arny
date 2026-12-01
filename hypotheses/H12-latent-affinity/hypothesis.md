---
id: H12
title: "Latent affinity behind a monotone response, fitted per protein"
status: proposed          # proposed | validated | rejected | tested
tier: "B"
cost: "~10 min GPU"
patch:
  model.name: latent_affinity
requires:
  - model.name
falsified_if: >
  the fitted link is indistinguishable from the identity, or the model loses to a plain rank-loss regression (H06) on every axis -- then the latent-variable framing bought nothing a monotone transform does not
---
# H12 — Latent affinity behind a monotone response, fitted per protein

**Claim.** Fit a latent binding score from the sequences and map it to `rscore` through a monotone link with **per-protein** parameters, saturating only at the *top* (the assay's dynamic range runs out when repression is complete) and left unbounded below, where a separate component handles the inverted-response tail. The latent scale is the interpretable output; `rscore` is its distorted view.

**Why it might be false.** `rscore` is already a constructed statistic — a log-likelihood ratio of a dose-response summary — not a raw fluorescence reading. A monotone link on top of a statistic that was itself built to be comparable may be modelling an artifact of that construction rather than any physics. And H06's rank transform achieves monotone invariance for free.

**What we measure.** Against H06 (rank loss) and H27 (two-part), not against raw L2. The additional thing this must deliver to justify its cost: a per-protein dynamic-range estimate that matches the known binder counts (987 PP7, 683 MS2, 1,404 Qβ) and the known sd ordering (9.9 / 20.9 / 33.1).

**Falsified if:** the fitted link is indistinguishable from the identity, or the model loses to a plain rank-loss regression (H06) on every axis -- then the latent-variable framing bought nothing a monotone transform does not

## Revised on the reveal

> Rewritten **2026-12-01**, when the problem statement and dataset landed. **The premise was wrong and has been rebuilt.** Prep expected a bounded brightness readout saturating at both ends — floor `B_min`, ceiling `B_max`, a sigmoid between them. The real label is an unbounded log-likelihood ratio spanning −249 to +42.7, and the two tails are not symmetric: the upper end is a real dynamic-range limit, the lower end is a *qualitatively different event* (the reporter brightening under induction), which now belongs to **H27**. Demoted from tier A to tier B and from `tested` to `proposed`, because its synthetic result validated a link function that does not describe this assay.

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
