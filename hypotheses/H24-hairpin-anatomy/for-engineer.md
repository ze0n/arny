# H24 — for an engineer

`features.rna_anatomy=True` adds `fp.hairpin_anatomy(structure, aptamer_rna)`: walk the dot-bracket, emit `(lower_stem_len, bulge_len, upper_stem_len, loop_len, loop_seq_kmers, bulge_seq, closing_pair_identity, pair_identity_at_distance_k_from_loop)`. Pure string work, no ViennaRNA, cached per unique `(structure, aptamer_rna)` pair — 9,850 of them.

**Parse carefully.** 117 rows have `mfe == 0.00` and no real fold, and some dot-brackets have no bulge at all. Emit an explicit `has_bulge=0` rather than a zero length that the GBDT reads as a continuous value sitting next to a 2 nt bulge.

**The confound to watch:** `site_length` correlates with `rscore` at ρ = 0.23 (PP7), and the anatomy lengths sum to `site_length`. Pair this against a baseline that *already* contains `site_length` and `mfe` (H26), or the gain is just length laundered through four columns.
