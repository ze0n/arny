---
id: H14
title: "The leakage gap survives a stricter clustering threshold"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "seconds"
patch:
  split.aptamer_cluster_dist: 4
requires:
  - split.aptamer_cluster_dist
falsified_if: >
  the gap is unchanged across thresholds 4/8/16 -- then clustering is not actually doing anything
---
# H14 — The leakage gap survives a stricter clustering threshold

**Claim.** The random-vs-unseen gap is a property of sequence similarity, and tightening or loosening the cluster radius moves it predictably.

**Why it might be false.** If the library has no near-duplicates, clustering is a no-op and the gap comes from somewhere else.

**What we measure.** The leakage gap (random minus unseen_aptamer) at cluster distances 4, 8 and 16.

**Falsified if:** the gap is unchanged across thresholds 4/8/16 -- then clustering is not actually doing anything

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
