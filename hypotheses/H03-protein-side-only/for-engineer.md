# H03 — for an engineer

All RNA feature blocks off, protein physchem on, same GBDT. A tree on protein-only features
effectively learns the per-protein mean, without needing a new fitter.

**Why not `model.name=mean`:** that fitter returns the *global* mean — a constant — so
Spearman is undefined (NaN) by construction. Verified: `random-mean-...  spearman=nan`.
It is a valid RMSE dummy, not a rank baseline. This feature ablation is the right instrument
and it stays a pure config patch.

On `unseen_protein` expect a collapse: held-out proteins were never seen, so there is nothing
to recognise. That asymmetry between axes is the signal, not a bug.

**Run this first on real data.** It costs seconds and can reframe the whole result: if it
reaches rho ~0.6 where H01 reaches 0.85, the honest headline is 'we explain 0.25 beyond
protein identity', not '0.85'.
