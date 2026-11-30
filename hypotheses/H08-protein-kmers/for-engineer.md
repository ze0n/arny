# H08 — for an engineer

`features.protein_kmer=True` adds 400 2-mer counts. `data.profile()` already emits a warning
when `n_unique_proteins < 20`, saying an unseen-protein claim is not supportable — read that
line before interpreting this one.

The tell for identity-encoding: a gain on `random` and `unseen_aptamer` with no gain, or a
loss, on `unseen_protein`. That is the signature of features that index the protein rather
than describe it.

Cheap enough to always run, but never report it without the protein count next to it.
