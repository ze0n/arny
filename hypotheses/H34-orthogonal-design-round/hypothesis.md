---
id: H34
title: "Design orthogonal sites and state what would falsify them"
status: proposed          # proposed | validated | rejected | tested
tier: "B"
cost: "~2h on top of a frozen model"
patch:
  model.name: design_search
requires:
  - model.name
falsified_if: >
  the proposed sites are not separable from random hairpins of matched length and MFE under a model that never saw their cluster -- the design is the model's blind spot, not a prediction
---
# H34 — Design orthogonal sites and state what would falsify them

**Claim.** Using the H30 decomposition as an objective — maximise one protein's residual, minimise the other two, penalise sequence identity to existing sites and to each other — we can propose a panel of orthogonal binding sites, each with held-out evidence and an explicit falsification condition.

**Why it might be false.** A design search optimises the model's errors as happily as its knowledge. Without an out-of-distribution check the top candidates will land wherever the model is most overconfident, which on this data is the outer mutational shell.

**What we measure.** Build the panel, then validate it the only way two days allow: (a) each candidate scored by models that never saw its sequence cluster, (b) distance-to-training-data per candidate with an out-of-confidence flag, (c) the known orthogonality failures as positive controls — QCP binds the MS2 wild-type site and MCP binds the Qβ site, so our model must reproduce those *failures* before its successes are worth anything.

**Falsified if:** the proposed sites are not separable from random hairpins of matched length and MFE under a model that never saw their cluster -- the design is the model's blind spot, not a prediction

**Judging criterion it serves.** **Originality** and **Insight** — the organisers' fourth direction, "Design, not only prediction", with its own instruction: "make the argument from your own held-out evidence and say what would falsify it."

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
