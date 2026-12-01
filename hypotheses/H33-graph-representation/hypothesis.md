---
id: H33
title: "A base-pair graph makes a 19 nt and a 25 nt site the same object"
status: proposed          # proposed | validated | rejected | tested
tier: "B"
cost: "~4h build + ~30 min GPU"
patch:
  model.name: gnn
  features.rna_graph: true
requires:
  - model.name
  - features.rna_graph
falsified_if: >
  the GNN does not beat H24 (anatomy features in a GBDT) on unseen_cluster after a fair tuning budget -- the graph was a harder route to the same information
---
# H33 — A base-pair graph makes a 19 nt and a 25 nt site the same object

**Claim.** Representing each site as a graph — nucleotides as nodes, backbone and base pairs as edges — removes the length confound structurally rather than statistically, and lets a message-passing model see positions that are far apart in sequence and adjacent in the fold. Its advantage should be largest on `outer_shell` and `lopo_*`.

**Why it might be false.** With only 388 distinct structures over 9,850 sites, a GNN may simply overfit a small structure vocabulary that H24's four anatomy numbers already encode — at ten times the build cost and with none of the interpretability.

**What we measure.** GNN versus H01 versus H24, same folds, all axes. The specific prediction to check: the GNN's advantage should *grow* on `outer_shell` and `unseen_cluster` relative to `random`. If its advantage is flat or shrinks, the graph bought capacity, not invariance.

**Falsified if:** the GNN does not beat H24 (anatomy features in a GBDT) on unseen_cluster after a fair tuning budget -- the graph was a harder route to the same information

**Judging criterion it serves.** **Originality** and **Generalisation** — the organisers list graphs first among the promising directions and have TuringDB on site to support it.

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
