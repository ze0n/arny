# H32 — for an engineer

Two separable deliverables; do the first in hour one.

**(1) The ceiling on every plot.** One line in `report.py` draws ρ = 0.87 with its CI band, and every bar is read against it. Costs nothing, reframes every result, and directly answers the problem statement's "What is a good benchmark in this case?"

**(2) Precision weighting.** Fit the within-group sd against predictors available on all rows (`|rscore|`, `rbp`, `site_length`), then pass `1/sd²` as CatBoost sample weights. Expect heavy overlap with the H27 tail story — extreme rows are noisy rows — so run the two separately before stacking, or they will claim the same gain twice.

**Do not hold the 155 replicate rows out.** They are 0.6% of the data and we want them in training; use them for the noise model and accept the mild circularity, stated out loud.
