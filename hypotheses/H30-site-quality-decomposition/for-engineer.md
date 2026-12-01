# H30 — for an engineer

Build it as an additive model, not a neural two-tower: a GBDT on site features fitted to the cross-protein mean, then three GBDTs on the residuals. Two hours, interpretable, degrades gracefully. A learned protein embedding over three categories is a lookup table with extra steps.

**Identifiability needs the crossed subset.** Fit `q(site)` on the 6,003 fully crossed sites only, then apply it to the rest. Fitting the shared term on the unbalanced full table confounds it with the protein main effect.

**On `lopo_*` this is the strong baseline to beat** (H29): predict the held-out protein with `q(site)` alone and a zero residual. If no protein representation beats that, the honest conclusion is that the dataset supports site-quality transfer and not protein transfer. Say it — negative results count fully.
