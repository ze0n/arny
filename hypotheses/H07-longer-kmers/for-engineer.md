# H07 — for an engineer

`features.rna_kmer_k=[3,4,5,6]` takes the feature count from ~361 to ~4800 — more columns
than rows, in all likelihood.

**The diagnostic is the divergence, not the level.** If `random` improves while
`unseen_aptamer` degrades, you have measured memorisation directly, and that plot is a better
slide than any accuracy number. Constant columns are dropped in `features.py`, which will
silently remove most of the 6-mers on a small library — check the retained feature count in
the run log before interpreting.

Interacts with H15: more features may need more tree depth to be usable at all.
