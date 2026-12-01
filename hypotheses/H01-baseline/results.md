# H01 — results

**Resolution: `validated`** — the synthetic-data run below is void after the 2026-12-01 dataset reveal. Re-measure on `interactions.csv`.

Run on **synthetic** data, 5 seeds, before the registry existed (`git_commit 0b576aa`, `dirty=1`).

| axis | rho |
|---|---|
| random | **0.847** |
| unseen_aptamer | 0.788 |
| unseen_protein | 0.776 |
| unseen_both | 0.758 |

The random -> unseen_both drop of **0.089** is the leakage gap, and it is the headline result:
it exists only because the splits cluster near-duplicates before holding them out.

**Caveat that matters:** the synthetic generator is k-mer-additive by construction, so this
model is playing on home turf. Re-measure on real data before believing the ranking.
