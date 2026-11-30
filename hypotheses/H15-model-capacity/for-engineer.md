# H15 — for an engineer

`model.depth=8`, `model.iterations=2000`. Pair with H07 — more features plausibly needs more
depth, and testing them separately may understate both.

The failure mode to watch is `random` up, `unseen_both` down. That is overfitting to
sequence clusters and it is a result worth reporting, not a tuning failure to hide.

Keep this away from the H01 baseline itself. Once you start tuning the reference, nothing is
comparable to anything earlier in the log.
