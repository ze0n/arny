# H24 — for a biologist

The problem statement is explicit: *"Specificity is structural: mutations in the loop or the bulge abolish binding, while changes in the stems that preserve the pairing are largely tolerated. The positions that decide the outcome sit far apart in the sequence and next to each other in the fold."*

A bag of k-mers cannot express that sentence. It sees `GAGGAU` and has no idea whether those bases sit in a loop, in a bulge, or paired into a stem. The dataset already hands us the fold as a dot-bracket string, so the fix is a parser, not a model.

The three proteins read the anatomy differently, and the dataset README tabulates how:

| | upper stem | loop | bulge |
|---|---|---|---|
| **PCP** (PP7) | 4 bp or more | 5-8 nt, some sequence specificity | weak; tolerates none or 2 nt |
| **MCP** (MS2) | 2 bp | 4-5 nt, conserved signature | **required** |
| **QCP** (Qβ) | between the two | | tolerates some deviation |

So the real test is not whether anatomy predicts. It is whether a model given anatomy **rediscovers this table**. If it does, we can show a jury a figure where the learned preference per protein matches a published table nobody fed the model.
