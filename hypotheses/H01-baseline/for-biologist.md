# H01 — for a biologist

Every later claim is a difference against this one, so it has to be a model nobody can argue with: count short subsequences of the RNA site, add a few bulk properties, add which of the three proteins it is, fit a gradient-boosted tree.

What it deliberately does **not** know: how the site folds, which part of the fold a given base sits in, or anything learned from outside this file. Those are the hypotheses. This is the thing they have to beat.

Two numbers give it scale. Katz et al. fitted a deep network to this same data, using nothing external except predicted secondary structure, and reached about **ρ = 0.5** — and several architectures gave the same answer, which is itself a hint that the easy signal is quickly exhausted. Repeat measurements of the same pair agree at r = 0.76, which puts the real ceiling near **0.87**. So the interesting range is narrow and we should know where in it we are from the first hour.

Note that this baseline is no longer the only one. **H26** fits the same model on three columns that contain no sequence at all — site length, the cloning suffix, and folding energy — and whatever it reaches is the real floor.
