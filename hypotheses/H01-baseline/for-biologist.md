# H01 — for a biologist

Before asking whether a clever model helps, we need to know how much of the signal is
simple. This model counts short letter-patterns in the aptamer (every 3- and 4-letter
window: `GGC`, `AUGC`, ...) and adds basic chemistry of the protein — charge, size,
hydrophobicity. No structure, no evolution, no learned representation.

If this already predicts brightness well, then binding in this dataset is largely driven
by *composition*: which short motifs are present, and the gross chemistry of the partner.
That is a real biological finding, and it is the honest yardstick. On many mutagenesis
libraries this kind of model lands within a few points of deep networks.

If it predicts badly, that is equally informative: it means the signal lives in
combinations — this motif *with* that protein pocket — and we need models that can
represent interaction rather than addition.
