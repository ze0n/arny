# H03 — for an engineer

`model.name=mean` fits the training-set mean per protein group and predicts it for every
test row. On `unseen_protein` it necessarily falls back to the global mean, so expect ~0
there — that asymmetry is the point.

**Run this first on real data.** It costs seconds and it reframes everything: if it reaches
rho ~ 0.6 on a random split, then H01's 0.85 is mostly protein identity plus a little
aptamer signal, and the honest headline becomes "we predict 0.25 of residual variance",
not "we predict 0.85".

Pair it with `suspect_dead()` from `data.py`, which flags proteins reading bright for every
aptamer with little spread.
