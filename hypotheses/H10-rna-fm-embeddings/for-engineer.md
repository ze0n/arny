# H10 — for an engineer

`features.rna_embedding=multimolecule/rnafm` mean-pools the final hidden states and caches
to `data/cache/emb/*.npz`. Loads offline via `arny.paths.resolve()` from
`data/models/multimolecule__rnafm` — `predownload.py` snapshots there, not into the HF cache,
which is why `from_pretrained(local_files_only=True)` fails without the resolver.

640 extra dimensions on a few thousand rows. Expect the GBDT to use few of them, and expect
the gain to be inside the noise unless the library is large.

If it helps on `unseen_aptamer` specifically, that is the interesting result: it would mean
the embedding generalises across sequence clusters where k-mers do not.
