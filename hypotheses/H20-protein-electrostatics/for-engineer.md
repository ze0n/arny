# H20 — for an engineer

**Knob does not exist yet.** Needs: monomer structure prediction per unique protein (cache
it — there are few proteins and many pairs), then a PB solver, then surface patch
descriptors.

**Include net charge in the baseline arm too.** Otherwise you will measure "charge helps",
which we already know, and claim it as "surface electrostatics help", which is a different
and much stronger statement.

Feasible only because the protein count is small. Verify the structure predictions are
plausible before trusting any feature derived from them.
