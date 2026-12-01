# H15 — for an engineer

`model.depth=8`, `model.iterations=2000`. Pair with H07 — more features plausibly needs more
depth, and testing them separately may understate both.

The failure mode to watch is `random` up, `unseen_both` down. That is overfitting to
sequence clusters and it is a result worth reporting, not a tuning failure to hide.

Keep this away from the H01 baseline itself. Once you start tuning the reference, nothing is
comparable to anything earlier in the log.

---

**2026-12-01, on the reveal.** 25,063 rows and ~9,850 effective independent units (sites), not the row count prep assumed. With only three proteins and strong within-family duplication, depth 8 and 2,000 iterations is a lot of capacity pointed at a small number of truly independent examples. Expect this to improve `random` and degrade `unseen_cluster` — and note that this *pattern*, not the level, is the informative outcome. Run it with H25's design-class split in the same table.
