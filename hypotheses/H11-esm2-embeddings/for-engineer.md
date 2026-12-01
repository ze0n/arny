# H11 — for an engineer

`features.protein_embedding=facebook/esm2_t12_35M_UR50D` (35M params, the small one — enough
for a first read and fast to cache). Mean-pooled, cached per unique sequence.

Must be pre-downloaded; `predownload.py --tier 2` and `arny.paths.resolve()` handle the
offline path. Verify before the venue — this is not something to discover on conference wifi.

**Report `n_unique_proteins` with the result, always.** With 40 proteins and a 0.126
seed-to-seed sd on that axis, you need >= 5 seeds before any unseen-protein claim is
defensible at all.
