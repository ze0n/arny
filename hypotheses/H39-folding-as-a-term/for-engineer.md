# H39 — for an engineer

**Look at the histogram of `P_competent` before building anything.** Compute it over the 9,850 unique sequences with ViennaRNA's partition function, counting ensemble mass on folds whose H24 parse matches the protein's preferred anatomy. If it is concentrated above 0.9, the gate is a constant, this hypothesis is dead for one CPU-minute of work, and that negative result still goes on a slide. Do not spend the two hours first.

If the distribution is wide: implement as a small differentiable model — `sigmoid(a·logit(P) + b)` times a learned bilinear binding score over H24 features, fitted jointly. Composes with H12 (which owns the link from a latent score to `rscore`) and should be measured against it, not stacked onto it blindly; both are latent-variable models and they will compete for the same variance.

**Arm (c) is the one that makes this honest.** Replacing `P_competent` with a free per-site parameter gives the model the same shape and none of the physics. If arm (c) matches arm (b), we have discovered that the architecture helps and the thermodynamics does not — which is a cleaner finding than a win would have been, and exactly the kind of negative result the organisers said counts fully.
