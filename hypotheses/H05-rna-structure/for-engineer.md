# H05 — for an engineer

`features.rna_structure=True` turns on `fp.rna_structure_features` via ViennaRNA 2.8.0,
cached per unique sequence to `data/cache/*.parquet` so the cost is paid once.

Watch the statistical trap in `docs/16` section 6: adding a correlated feature family to a
GBDT often moves rho by less than the seed-to-seed noise. On `unseen_protein` the seed sd is
**0.126**, so a single-seed "gain" of 0.02 is meaningless. Use >= 3 seeds and the paired
bootstrap, never the raw means.

If the gain is real but small, check whether it is concentrated in the censored tail — a
structure feature that only helps on dim pairs is still a finding.
