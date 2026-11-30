# H04 — for an engineer

`model.name=ridge` on exactly the same feature matrix. The comparison is only meaningful
paired on identical folds, which `report.py --compare` enforces by merging on `row`.

Caveat: a tie between ridge and GBDT can also mean the *features* are the bottleneck, not
the model class. If both plateau at the same number, that is evidence about the feature
space, not about additivity — follow with H05 or H10 before concluding anything.

Cheap, so run it on every axis. If ridge holds up on `unseen_both` where GBDT degrades, the
tree is memorising clusters.
