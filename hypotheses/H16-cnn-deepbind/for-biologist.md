# H16 — for a biologist

Counting k-mers discards *where* a motif sits and whether two motifs appear together at a
particular spacing. A convolutional network slides learned filters along the sequence, so it
can represent "this motif, near that one" — closer to how a protein actually reads an RNA.

The filters are also directly interpretable: each one can be drawn as a sequence logo, so
the model shows you the motifs it discovered rather than just a score. That turns a
prediction into a biological statement a wet-lab colleague can argue with.

This architecture has been the workhorse for motif-driven nucleic-acid binding since 2015,
which is both its recommendation and its limitation — it is the expected answer, not an
original one.
