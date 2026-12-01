# H26 — for an engineer

`features.trivial_only=True` short-circuits the feature builder to four columns. Seconds to run, and it must be run on **every** axis, because the confound does not decay the way the sequence signal does — a length effect survives a sequence-cluster split untouched, so the gap between H26 and H01 narrows as the split gets harder. That curve is a slide in itself.

**Then decide what to do about `suffix`.** Two defensible options: (a) keep it as a feature and report it as an assay covariate, (b) regress it out per protein before fitting. Do *not* silently drop it — 1,592 rows carry `CT` and they are not randomly distributed across design families.

This is the cheapest hypothesis in the registry and the one most likely to change what we claim on stage. Run it in the first hour.
