# H05 — for an engineer

`features.rna_structure=True` turns on `fp.rna_structure_features` via ViennaRNA, cached per unique sequence to `data/cache/*.parquet`. 9,850 unique sequences of ≤27 nt: the whole set folds in seconds, not minutes.

**Emit only what the file does not already contain.** `interactions.csv` ships `structure` (the MFE dot-bracket) and `mfe`. So compute: ensemble free energy, the MFE−ensemble gap, ensemble diversity, positional unpaired probabilities, and windowed accessibility of the loop region as parsed by H24. Do not re-emit MFE under a new name and then report a gain.

**Pair against H26, not H01.** H26 already holds `mfe`, so it is the only baseline that makes this a test of the ensemble rather than a test of thermodynamics-in-general. Measuring against a baseline that lacks `mfe` would credit ViennaRNA with a column the organisers handed us.

Watch the statistical trap in `docs/16` §6: adding a correlated feature family to a GBDT often moves ρ by less than the seed-to-seed noise. Use >= 3 seeds and the paired bootstrap, never raw means.

If the gain is real but small, check where it concentrates. A structure feature that only helps on the near-threshold rows, or only on one of the three proteins, is still a finding — and with MS2 wanting a mandatory bulge and PP7 not, a per-protein asymmetry is the outcome to hope for.

---

**The stronger form.** The problem statement says "folding thermodynamics can enter as a term in the model itself", which is more than a feature request. **H39** takes it literally: the ensemble mass on binding-competent folds as a multiplicative gate rather than a column. H05 is the features-in-a-GBDT arm of that comparison, and it is the arm H39 has to beat — so the partition-function quantities computed here are reused there, not recomputed.
