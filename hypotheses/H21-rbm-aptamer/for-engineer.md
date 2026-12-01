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

---

**2026-12-01, on the reveal — better posed than expected, with one caveat.** An RBM wants fixed-length, aligned sequences. Prep assumed ~80 nt SELEX aptamers, which would have needed alignment work; the real sites are 14–27 nt hairpins with a shared four-element anatomy, so **H24's parse gives a natural alignment** — align on the loop and the closing pair, pad each element. 9,850 sequences over an alphabet of 4 at length ≤27 is a comfortable RBM.

The caveat: these sequences were *designed*, not *selected*. The Di Gioacchino SELEX work models a distribution produced by rounds of selection, where sequence frequency carries fitness information. Here frequency carries only what the library designers chose, so the RBM must be fitted on the label (strong binders as the positive set) rather than on the library's composition. Say that explicitly — the distinction is the kind of thing a statistical-physics reader will check first.

Its generative half now has a concrete job: candidate proposal for **H34**.
