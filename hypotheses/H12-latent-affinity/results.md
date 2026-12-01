# H12 — results

**Resolution: `proposed`** — premise revised 2026-12-01 on the dataset reveal. Any numbers below are from synthetic data and are void; re-measure on `interactions.csv`.

Run on **synthetic** data, 3 seeds, all axes.

| axis | H12 | H01 | paired bootstrap |
|---|---|---|---|
| random | 0.828 +/- 0.004 | **0.847** | — |
| unseen_aptamer | 0.742 +/- 0.010 | **0.788** | **-0.0515, CI [-0.0731, -0.0305] — SIGNIFICANT LOSS** |
| unseen_protein | 0.668 +/- 0.088 | **0.776** | -0.0104, CI [-0.0407, 0.0198] — not significant |
| unseen_both | 0.686 +/- 0.066 | **0.758** | — |

**Loses on every axis; significantly on unseen_aptamer.**

What it *did* win on, and what is worth a slide anyway: it recovered the generator's
measurable range almost exactly — fitted **b_min 0.118 / b_max 0.963** against a true floor
of 0.10 and ceiling of 0.97. Its seed variance on unseen_aptamer is also half the baseline's.

Read this as indicting the *implementation*, not the premise: the synthetic signal is
k-mer-additive (home turf for the GBDT), censoring is only 16% of rows here, and the model
lacks the interaction head the design calls for. H17 is the rematch.
