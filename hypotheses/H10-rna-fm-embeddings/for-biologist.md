# H10 — for a biologist

A language model trained on millions of natural RNA sequences learns regularities —
which patterns fold together, which motifs recur across organisms — without being told
about any of it explicitly. The hope is that this transfers: the model's internal
representation of an aptamer encodes more about its shape and behaviour than a bag of
3-letter counts does.

The specific reason it might not: these aptamers did not come from nature. They were
selected from a random synthetic library over a handful of SELEX rounds. Their statistics
are those of a designed experiment, not of an evolved genome, so a model trained on
natural RNA may simply find them unfamiliar.

Measured throughput: 11.5 seconds per thousand 80-mers on the GTX 1080, so about 10 minutes
for 50,000 unique aptamers. Embedding is never the bottleneck.
