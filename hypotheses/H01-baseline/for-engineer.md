# H01 — for an engineer

`model.name=gbdt` over `rna_kmer(k=3,4) + rna_physchem + protein_physchem`, ~361 features.
CatBoost 600 iterations, depth 6, lr 0.05, with an sklearn HistGB fallback.

This run's `pred_path` is the left-hand side of every paired bootstrap, so it must exist for
the same `(axis, seed)` as anything you compare against. `report.py --compare H01-run H0x-run`
merges on `row` and refuses if `y_true` disagrees.

Do not tune it. A baseline you tuned and a challenger you tuned are not comparable unless you
tuned both equally hard, and you will not have time to. Its job is to be fixed.
