# H28 — for an engineer

Two variants worth trying, and they are different claims:

1. `zscore_per_protein` — subtract the protein's median, divide by its IQR. Robust: the mean and sd are both eaten by the −249 tail.
2. `rank_per_protein` — rank within protein, which also handles the tail (composes with H06).

**Report per-protein ρ alongside pooled ρ on every hypothesis for the rest of the event.** That is a one-line change to `metrics.py` and it is worth more than most feature work: it is how we notice that a "gain" came entirely from Qβ.

Note the interaction with H29: you cannot standardise using the held-out protein's own statistics without leaking. Use the training proteins' pooled scale and accept the mismatch, or predict ranks only and report rank metrics.
