# H23 — for a biologist

Withhold protein identity entirely. The model sees a hairpin and must guess how well it is repressed, without being told which of the three coat proteins is doing the repressing.

It should not be hopeless, and the data says how far from hopeless. Among the 6,003 sites measured against all three proteins, the rank correlations between proteins are 0.23 (MS2–PP7), 0.27 (PP7–Qβ) and 0.28 (MS2–Qβ). A site that works for one is somewhat more likely to work for another — about 5–8% of shared variance. That shared part is plausibly just *is this a well-formed, accessible hairpin at all*, which no protein can bind without.

The remaining ~92% is specificity: the thing that makes MS2's protein want a mandatory bulge and a 2 bp upper stem, and PP7's want 4 bp or more and no bulge in particular.

So the gap between this model and the full one is **the specificity budget** — how much of this assay is recognition rather than general bindability. That is a number worth putting on a slide, and it is the quantity **H30** fits explicitly as a shared term plus per-protein residuals.

It has a second job, which is why it was promoted to run by default. A model that never uses protein identity transfers to a *held-out* protein for free. So it is the baseline every unseen-protein claim in **H29** has to beat. If nothing beats it, the honest conclusion is that this dataset supports claims about site quality and not about protein transfer — and with three proteins, that would not be surprising.
