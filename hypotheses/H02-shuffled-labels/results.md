# H02 — results

**Resolution: `validated`** — the synthetic-data run below is void after the 2026-12-01 dataset reveal. Re-measure on `interactions.csv`.

Run on **synthetic** data, all four axes.

**|rho| <= 0.04 everywhere. PASS.** No label leaks into any feature, and the cluster-aware
splits do not leak across the holdout boundary.

Re-run this the moment real data arrives, and again after any change to `splits.py` or
`features.py`.
