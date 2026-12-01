# H29 — for an engineer

Add `lopo_pp7` / `lopo_ms2` / `lopo_qb` to `splits.py`. Trivial to implement, and it **replaces the old `unseen_protein` axis**, which clustered proteins by 3-mer cosine — meaningless over three sequences.

**Three things will silently break:**

1. Any one-hot or label-encoded `rbp` feature becomes an unseen category at test time. CatBoost will fall back to a prior; be sure you know which one.
2. `edit_dist_pp7/ms2/qb` are three columns, one per protein. The held-out protein's column is *available* at test time and is a legitimate feature, but training on all three and then relying on the held-out one is a subtle asymmetry. Prefer a single `edit_dist_to_this_proteins_wt`, pivoted per row.
3. Per-protein standardisation (H28) cannot use held-out statistics. Rank metrics only, or accept the scale mismatch and state it.

Expect low numbers. A held-out ρ of 0.2 that beats the mean predictor and respects the homology ordering is a better result than 0.5 on a random split, and the jury has said so in writing.
