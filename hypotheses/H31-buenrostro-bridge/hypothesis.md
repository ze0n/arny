---
id: H31
title: "Pretrain on in-vitro MS2 affinity, predict the in-vivo screen"
status: proposed          # proposed | validated | rejected | tested
tier: "B"
cost: "~3-4h build + ~1h GPU"
patch:
  data.pretrain: buenrostro2014
  model.name: transfer
requires:
  - data.pretrain
  - model.name
falsified_if: >
  in-vitro pretraining does not beat the same architecture trained from scratch on MS2 rows, on any split axis -- the assays stay unbridged
---
# H31 — Pretrain on in-vitro MS2 affinity, predict the in-vivo screen

**Claim.** Buenrostro 2014 measures MS2 affinity in vitro for 129,248 sequences — 13× this entire screen. Pretraining a site representation on it and fine-tuning on the in-vivo MS2 rows beats training on the in-vivo rows alone, and the gain survives a sequence-cluster split.

**Why it might be false.** Published agreement between the two assays is **r = 0.17** across the full overlap. In-vitro affinity and in-vivo repression are measured through different physics — ribosome accessibility, expression and folding all enter the second and none enter the first. The consensus that these cannot be combined may simply be right.

**What we measure.** MS2 rows only, identical folds, three arms: (a) from scratch, (b) in-vitro pretrained then fine-tuned, (c) in-vitro only, zero-shot. Report all three. Arm (c) establishes the r = 0.17 baseline ourselves rather than citing it.

**Falsified if:** in-vitro pretraining does not beat the same architecture trained from scratch on MS2 rows, on any split axis -- the assays stay unbridged

**Judging criterion it serves.** **Originality** — the problem statement names this as the hardest side quest and sets the bar explicitly: "If you cross assays and clear that, you have done something." Criterion (i) rewards a bold approach that partly fails over a safe one that works.

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
