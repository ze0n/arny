---
id: H29
title: "Leave-one-protein-out is the only honest unseen-protein test, and homology sets its difficulty"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "minutes"
patch:
  split.axis: lopo_qb
requires:
  - split.axis
falsified_if: >
  all three held-out proteins score at or below the per-protein mean predictor, i.e. nothing about protein identity transfers and the dataset cannot support unseen-protein claims
---
# H29 — Leave-one-protein-out is the only honest unseen-protein test, and homology sets its difficulty

**Claim.** With three proteins the only unseen-protein test is to hold one out entirely. Transfer should be measurably easier MS2↔Qβ, which are homologous coat proteins, than either→PP7, and that ordering is the result — a model whose transfer ignores homology has learned a lookup.

**Why it might be false.** Three proteins is three data points. The ordering could come out right by chance, and no protein representation can be *fitted* from three examples — it can only be imported from outside: ESM-2, the published anatomy preferences, or the wild-type site itself.

**What we measure.** Three folds: train on two proteins, predict the third. Compare against (a) the training proteins' mean, (b) a model given only the held-out protein's wild-type *site* as its identity, (c) a model given an ESM-2 embedding of the protein. Report all three held-out proteins in one table, with the homology relation stated next to each.

**Falsified if:** all three held-out proteins score at or below the per-protein mean predictor, i.e. nothing about protein identity transfers and the dataset cannot support unseen-protein claims

**Judging criterion it serves.** **Generalisation** — criterion (ii) says "Hold a protein out" in those words, and the problem statement names it as a side quest: "train on MS2 and PP7, predict Qβ. Note that MS2 and Qβ are homologous so the transfer is easier between them than to PP7."

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
