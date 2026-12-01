# H13 — for a biologist

Some rows in this file cannot answer the question we are asking them, and it is worth being deliberate about them rather than hoping the loss function copes.

**The unresolved ones.** The published threshold for calling a site a binder is `rscore` > 3.5. Of the 55 sites measured more than once, **11 — one in five — disagree with themselves** about which side of that line they fall on. Near the threshold, a single measurement simply does not determine the answer. Training a model to reproduce a coin flip teaches it noise, and scoring it on coin flips understates it.

**The extreme ones.** 13.5% of rows sit below −20 and the file bottoms out at −249. The dataset README computes its own replicate correlation after clipping to [−20, 50], which is a quiet admission that the untrimmed values are not comparable quantities. We can clip too, and say so.

The argument against doing either: those extreme rows are not randomly distributed. Qβ against MS2-family sites goes wrong 35% of the time, and Qβ against its own family only 11%. That pattern is a phenomenon, and deleting it is deleting a finding — which is the case **H27** makes for modelling the tail instead.

One rule holds whichever way this goes: whatever we drop from training, **we still score on the full test set**. Otherwise we have not built a better model, we have set an easier exam.
