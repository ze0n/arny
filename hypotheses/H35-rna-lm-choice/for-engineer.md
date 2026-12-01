# H35 — for an engineer

This **supersedes the bare H10**, which assumed one model (`multimolecule/rnafm`) and ~80 nt SELEX aptamers. Only 9,850 unique sequences of ≤27 nt, so every embedding set is minutes to compute and tiny to cache — run all of them, it is cheaper than arguing about which.

**Check the licence on every set of weights before using it.** The judging criteria make this a scored concern: "Published weights are not automatically open weights. A repository with no licence file grants you nothing." MultiMolecule is AGPL-3.0; RiNALMo's Zenodo release and RibonanzaNet's Kaggle notebooks both need reading. Record what we found in the README — the jury asked to be told.

**Pool intermediate layers, not the last one.** For a 20-token input the final-layer CLS is nearly uninformative. Try mean-pooled layers at 25/50/75% depth as separate arms — this is literally what "look under the hood" asks for. Also try per-position embeddings aligned to H24's anatomy elements: a loop-mean and a stem-mean vector rather than one site mean.
