# H02 — for an engineer

`data.shuffle_labels=True` permutes `y` and every `repN` column with one RNG draw, after
dedupe and before featurisation, so the pairing between X and y is destroyed while the
marginal distribution is untouched.

Watch for the classic false pass: if you shuffle *before* dedupe, or shuffle y but not the
replicate columns, the replicate ceiling silently disagrees with the labels and you get a
nonsense number that still looks like zero.

**This is also the regression test for `report.py`.** Keying recipes on `model+features`
instead of `config_hash` merged this control into its own baseline and showed rho=0.60 —
the mean of 0.847 and ~0. A broken pipeline passed review that way once already.
