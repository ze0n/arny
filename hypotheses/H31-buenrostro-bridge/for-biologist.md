# H31 — for a biologist

The central question of this hackathon, in the organisers' own words, is *"Can we enhance function prediction given an assay, drawing on information from outside?"* There are two kinds of outside: a pretrained model's weights, and another experiment's measurements. The second is harder and nobody has made it work here.

In vitro, you mix purified protein with RNA and measure how tightly they stick. In vivo, you ask whether a bound protein stopped a ribosome. The second depends on the first, and also on whether the RNA folded in a cell, whether the protein was expressed, and whether the ribosome could reach the start codon anyway. Those extra terms are why the two assays agree at r = 0.17 and not 0.8.

But r = 0.17 is not zero, and the shared part is affinity. If we can learn a representation on 129,248 in-vitro sequences and use it to predict the *affinity component* of the in-vivo label — leaving expression and accessibility to a separate term — we have separated two things the field currently treats as one number. That is a result even if the correlation gain is small.
