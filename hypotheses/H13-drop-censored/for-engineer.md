# H13 — for an engineer

Two independent switches, and they should be measured separately before being combined.

`data.winsorize=[-20, 50]` clips the target. This is the clip the dataset README itself applies when computing its replicate correlation (ρ = 0.757 clipped, 0.636 raw), so it is defensible by citation rather than by taste.

`data.drop_unresolved=True` drops training rows whose `rscore` lies within one estimated replicate sd of 3.5. The sd comes from H32's noise model; before that exists, use the median within-group sd of 3.36 as a flat band, i.e. drop rows in [0.14, 6.86]. Note that band is wide — check what fraction of rows it removes before trusting the result.

**The rule that makes this interpretable: evaluate on the full, unmodified test set in every arm.** It is very easy to drop hard rows from both train and test, watch ρ climb, and report a better model. Four arms, one test set.

Expect heavy overlap with H06 (rank transform handles the tail by construction) and with H27 (which models it rather than deleting it). Run all three as singles before stacking any of them, or they will each claim the same gain.
