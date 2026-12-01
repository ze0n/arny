# H21 — for an engineer

**Knob does not exist yet.** RBM over one-hot aptamer sequence. Cheap, CPU-only, 1-2 hours
of compute.

Architecturally it models the aptamer side alone, so as a pure scorer it cannot represent
pair specificity — expect it to lose to H01 on rho. **Judge it on the generative panel and
the interpretability artifacts, not on the leaderboard metric**, and say so up front rather
than being asked.

Pair the generated sequences with H01 or H17 as the scorer to rank them. Report whether
generated sequences fall inside or outside the training clusters — generating near-duplicates
of the training set is not design.
