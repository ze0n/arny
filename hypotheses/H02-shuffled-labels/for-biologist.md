# H02 — for a biologist

Shuffle the labels so that each site-protein pair is matched to some other pair's measurement, then fit the whole pipeline. The honest answer is **zero correlation**. Anything else means a feature is carrying the label, and every other result in the registry is void until it is found.

This dataset has four concrete ways to leak, all of them things somebody helpfully included:

- **`design_class`.** Variants in one family are near-identical by construction, so the family label is a strong hint about the measurement.
- **`edit_dist_pp7` / `_ms2` / `_qb`.** Distance to each wild type — fine as features, but they jointly pin down roughly where in the library a variant sits.
- **`replicate_group`.** Non-empty on exactly the 155 rows that were measured more than once. A model that notices the column is non-empty has found a subset with a different label distribution.
- **`variant_id`.** A string containing the design family and an index. Never let it near a model.

The dataset authors already removed one leak for us and said so: a `ddg` column that was an exact affine function of the label on the top 1,870 rows. Its presence alone leaked which rows those were. That is the standard to work to — and the reason this control runs after *every* change to the features or the splits, not once.
