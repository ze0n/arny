---
id: H37
title: "One graph, one edge type per assay — the bridge as an architecture"
status: proposed          # proposed | validated | rejected | tested
tier: "C"
cost: "~6h build + ~1h GPU"
patch:
  model.name: hetero_gnn
  features.rna_graph: true
  data.pretrain: buenrostro2014
requires:
  - model.name
  - features.rna_graph
  - data.pretrain
falsified_if: >
  the heterogeneous multi-assay graph beats neither H33 (one assay, one graph) nor H31 (two-stage pretrain and fine-tune) -- then the shared structure was not what made the bridge work, and a simpler pipeline is the right answer
---
# H37 — One graph, one edge type per assay — the bridge as an architecture

**Claim.** Put both assays on **one** graph. Nucleotides are nodes; backbone and base pairs are structural edges; each measurement is an edge from a site to a protein, **typed by which assay produced it** — in-vivo `rscore` here, in-vitro affinity from Buenrostro. Predicting `rscore` becomes typed edge regression, and the in-vitro measurements inform it through the structure they share rather than through a separate pretraining stage.

**Why it might be false.** Two assays, one of which covers only MS2, over a structure vocabulary of 388 folds. The heterogeneous machinery may buy nothing that H31's two-stage pretrain-then-fine-tune does not, at three times the build cost — and a relational GNN has many more ways to fail silently than a GBDT does.

**What we measure.** Three arms on the MS2 rows, identical folds: H33 (single-assay graph), H31 (two-stage transfer), H37 (one graph, two edge types). The question is not whether H37 wins but whether the *shared structure* is the mechanism — so also run H37 with the structural edges removed, leaving only the bipartite measurement edges. If that ablation loses little, the graph was bookkeeping.

**Falsified if:** the heterogeneous multi-assay graph beats neither H33 (one assay, one graph) nor H31 (two-stage pretrain and fine-tune) -- then the shared structure was not what made the bridge work, and a simpler pipeline is the right answer

**Judging criterion it serves.** **Originality** — it is the organisers' own synthesis of two of their four directions, and the one sentence of the problem statement the first pass of this registry did not act on.

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
