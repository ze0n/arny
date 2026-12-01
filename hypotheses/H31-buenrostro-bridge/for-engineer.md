# H31 — for an engineer

**Highest build cost in the registry, and only MS2 is covered** — Buenrostro has no PP7 or Qβ, so any gain appears on a third of the rows. Budget accordingly: this is the one stretch, or it is skipped. Decide once, at T+6, and do not revisit.

Steps: fetch the Buenrostro set, map its sequence representation onto ours (lengths and flanks differ — this is the real work, not the modelling), pretrain a site encoder against the in-vitro target, fine-tune on in-vivo MS2.

**Two leaks to guard.** The MS2 wild-type site and its literature variants appear in both datasets; cluster across the *union* before splitting, not within each separately. And the `ms2_LitGreenleaf` family is literature-derived, so some of those sequences may be *in* Buenrostro — holding them out of the in-vivo test while pretraining on them is a direct leak.

Composes with H30: pretrain the shared `q(site)` term, not the whole model.
