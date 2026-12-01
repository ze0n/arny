# H36 — for an engineer

`outer_shell`: `min(edit_dist_pp7, edit_dist_ms2, edit_dist_qb) <= 4` is the inner shell, 18% of rows; the rest is outer. `inner_shell` is the same mask reversed. Both are one line in `splits.py`.

**This is the axis for the headline plot**, alongside `unseen_cluster`. The old axis set (`random` / `unseen_aptamer` / `unseen_protein` / `unseen_both`) came from a two-sided interaction matrix that does not exist here: with three proteins, `unseen_protein` is H29's leave-one-out and `unseen_both` is not a meaningful fourth cell.

Watch the interaction with H25: design families are organised *by* mutation type, so holding out the outer shell partly holds out `_combs`. Report the overlap between the two splits so nobody reads them as independent evidence.
