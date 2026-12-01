# H10 — results

**Resolution: `validated`** — premise revised 2026-12-01 on the dataset reveal. Any numbers below are from synthetic data and are void; re-measure on `interactions.csv`.

Run on **synthetic** data.

**Gain: +0.0109 rho. Paired bootstrap CI [-0.0003, 0.0226], n=1004. NOT SIGNIFICANT.**

The CI contains zero by a hair. This does not go on a slide as a win.

Two honest caveats pointing opposite ways: the synthetic generator plants a k-mer-additive
signal, which is exactly what the baseline eats and gives a language model nothing extra to
find — so this is a pessimistic test. But equally, a real SELEX library may be *further*
out of RNA-FM's distribution than the synthetic one. Re-measure on real data; do not carry
this verdict over.
