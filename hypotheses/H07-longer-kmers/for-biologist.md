# H07 — for a biologist

Aptamer recognition motifs are typically 6-12 nucleotides. Counting only 3- and 4-letter
windows may be too blunt to see them: the model sees that `GGC` is common but not that
`GGCAUG` specifically is the thing the protein grips.

The risk is the opposite failure. A 6-mer in an 80-nucleotide aptamer is close to unique.
Give the model enough long k-mers and it stops learning motifs and starts learning
*identities* — effectively memorising which exact sequences were bright. That looks
excellent on a random split and collapses on unseen aptamers.

So this hypothesis is really a test of the splits as much as of the features.
