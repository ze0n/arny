# H14 — for a biologist

SELEX libraries are full of near-relatives: the same winning sequence with one or two
mutations, recovered many times over. If you split such a library at random, close relatives
land on both sides of the train/test line and the model gets credit for recognising
something it has effectively already seen.

Grouping similar sequences before splitting removes that. This hypothesis asks how sensitive
the result is to *how* similar counts as similar. At a Hamming radius of 4 only very close
relatives are grouped; at 16, whole families are.

If the leakage gap grows as the radius grows, we have measured the similarity structure of
the library directly — that curve is a far better slide than a single number, because it
shows the gap is a real property of the data rather than an artifact of one arbitrary
threshold.
