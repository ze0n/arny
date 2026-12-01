# H19 — for an engineer

**Knob does not exist yet.** Either explicit pairwise position features, or self-attention
over sequence positions on top of H10/H16 representations.

Parameter count scales as L^2 x 16 for an RNA of length L. At L=80 that is ~100k
interaction parameters against a few thousand rows — regularise hard or restrict to
positions that co-vary, and report the effective number used.

Check against H04 before building: if ridge already matches the GBDT, the landscape is
additive and this is the wrong direction entirely. **H04 is a cheap gate on this
expensive hypothesis** — run it first.
