---
id: H25
title: "design_class is the leak: splitting by it collapses the score"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  split.axis: unseen_design_class
requires:
  - split.axis
falsified_if: >
  the gap between a split by site and a split by design_class is under 0.05 rho, i.e. design families are not near-duplicate sets after all
---
# H25 — design_class is the leak: splitting by it collapses the score

**Claim.** A split that holds out whole `design_class` families scores materially worse than a split by `aptamer_id`, because variants within one class are near-identical by construction. The size of that gap is our headline rigour number.

**Why it might be false.** `design_class` alone explains only R² = 0.053 of `rscore`, so the classes may be more heterogeneous than their names suggest, and `_combs` — the bulk of the library — may already mix the design axes enough that holding it out changes little.

**What we measure.** Same recipe, five axes: `random`, `unseen_site`, `unseen_cluster`, `unseen_design_class`, `outer_shell`. Report the ladder, not one number. The monotone decrease *is* the result.

**Falsified if:** the gap between a split by site and a split by design_class is under 0.05 rho, i.e. design families are not near-duplicate sets after all

**Judging criterion it serves.** **Scientific rigour** — "No splits are provided. Choosing them is part of the problem." The dataset README states flatly that `design_class` *"is a strong feature and a strong leak"*.

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
