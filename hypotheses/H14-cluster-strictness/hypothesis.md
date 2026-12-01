---
id: H14
title: "The leakage gap survives a stricter clustering threshold"
status: validated          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  split.aptamer_cluster_dist: 2
requires:
  - split.aptamer_cluster_dist
falsified_if: >
  the gap is unchanged across thresholds 1/2/3/4, i.e. clustering is not actually doing anything that splitting by `aptamer_id` did not already do
---
# H14 — The leakage gap survives a stricter clustering threshold

**Claim.** Holding out sequence *neighbourhoods* rather than individual sites costs real correlation, and the cost grows monotonically with the clustering radius. On 14–27 nt sites the meaningful radii are 1 to 4 edits, not 4 to 16.

**Why it might be false.** Variants here are already organised into 48 design families of near-identical sequences (H25), so clustering by edit distance may simply rediscover `design_class` — in which case H25's split is the better-motivated one and this is redundant.

**What we measure.** Thresholds 1/2/3/4, same recipe, same seeds. Report the ladder *and* the adjusted Rand index between the edit-distance clusters and `design_class`. If they agree, say so and keep one.

**Falsified if:** the gap is unchanged across thresholds 1/2/3/4, i.e. clustering is not actually doing anything that splitting by `aptamer_id` did not already do

## Revised on the reveal

> Rewritten **2026-12-01**, when the problem statement and dataset landed. Thresholds retuned by an order of magnitude. The original 8 and 4 Hamming were sized for ~80 nt SELEX aptamers with near-duplicate families. On a 14–27 nt site, **a radius of 8 merges most of the library into one cluster** — the median variant is only 7 edits from its own wild type and the maximum is 18. Also promoted to `validated`: with no splits provided and generalisation an explicit criterion, the threshold ladder is a deliverable, not an option.

## Status

`validated` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
