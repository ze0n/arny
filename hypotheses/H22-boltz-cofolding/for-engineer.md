# H22 — for an engineer

**Rejected before implementation**, on the project's own analysis: tens of GPU-hours against
a 20-hour event and a single 8 GB Pascal card.

Reconsider only if the real dataset turns out to be tiny (a few hundred pairs), making
per-pair folding affordable, or if AWS supplies far more GPU than expected.

If you do run it, keep it off the feature path: ~20 hand-picked pairs, rendered, as an
interpretability and VR artifact. Budget it against the presentation, not the model.
