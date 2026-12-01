# H13 — for an engineer

`data.drop_censored=True` filters rows where `censored == 1` after dedupe.

**Comparability trap:** dropping rows changes the test set, so this is not a clean paired
bootstrap against H01 — different rows, different `y_true`. `report.py --compare` will refuse
the pair. To compare honestly, evaluate both models on the *uncensored* subset only, and say
so explicitly in the results.

Report `censored_frac` from the data dossier next to the number. At 16% it is a minor
question; at 40% it is the central one.
