# H19 — for an engineer

**Knob does not exist yet.** Either explicit pairwise position features, or self-attention
over sequence positions on top of H10/H16 representations.

Parameter count scales as L^2 x 16 for an RNA of length L. At L=80 that is ~100k
interaction parameters against a few thousand rows — regularise hard or restrict to
positions that co-vary, and report the effective number used.

Check against H04 before building: if ridge already matches the GBDT, the landscape is
additive and this is the wrong direction entirely. **H04 is a cheap gate on this
expensive hypothesis** — run it first.

---

**2026-12-01, on the reveal — this got substantially stronger.** The dataset turns out to be, in effect, a **deep mutational scan of three hairpins**: 48 design families built by mutating stems, bulges and loops around three wild types, with `_combs` (the largest family) being explicit *combinations* of single mutations whose individual effects are also measured. That is the exact data structure epistasis analysis was invented for, and it was not what prep expected.

The sharp version of the hypothesis: **fit single-mutation effects on the `_pre_*`, `_Stem_*`, `_loop*` and `_delEach` families, then predict the `_combs` family additively, and measure where additivity fails.** Where it fails is a mechanistic claim — the problem statement says the deciding positions "sit far apart in the sequence and next to each other in the fold", so epistasis should concentrate between base-paired partners. That is a testable, publishable-shaped statement and it pairs naturally with H24 and H33.

This may now be the single best candidate for the one stretch.
