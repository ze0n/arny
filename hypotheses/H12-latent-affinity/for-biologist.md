# H12 — for a biologist

The circuit readout is not proportional to binding strength. It is a squashed, S-shaped
function of it: below some affinity nothing changes because the repressor is already off,
above it nothing changes because the circuit is fully repressed. Fitting a straight
regression to that shape wastes effort at both ends.

This model writes the S-curve down explicitly and learns a hidden "affinity score" behind
it, along with where the floor and ceiling of the assay actually sit. Two payoffs: censored
measurements are handled by the model's *shape* rather than being deleted from the dataset,
and the hidden score is a clean, monotonic scale you can rank designs on.

**Never call that score a Kd.** It is a latent quantity on an arbitrary scale, not a
measured dissociation constant, and claiming otherwise in front of biophysicist judges would
be the kind of error that undoes an otherwise good presentation.
