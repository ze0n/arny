# H04 — for an engineer

`model.name=ridge` on exactly the same feature matrix. The comparison is only meaningful
paired on identical folds, which `report.py --compare` enforces by merging on `row`.

Caveat: a tie between ridge and GBDT can also mean the *features* are the bottleneck, not
the model class. If both plateau at the same number, that is evidence about the feature
space, not about additivity — follow with H05 or H10 before concluding anything.

Cheap, so run it on every axis. If ridge holds up on `unseen_both` where GBDT degrades, the
tree is memorising clusters.

---

**2026-12-01, on the reveal.** Still worth running, and cheap, but the comparison it was written for has moved. The question is no longer "is the landscape additive" in the abstract — it is whether a linear model on **H24's anatomy features** matches a GBDT on them. A linear model over interpretable structural elements, with readable coefficients per protein, is a *better* artifact than a GBDT if it scores within noise of it. Run ridge against H24, not only against H01.
