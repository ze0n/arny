# H30 — for a biologist

Among the 6,003 sites measured against all three proteins, the rank correlations between proteins are:

| | MS2 | PP7 | Qβ |
|---|---|---|---|
| **MS2** | 1.00 | 0.23 | 0.28 |
| **PP7** | 0.23 | 1.00 | 0.27 |
| **Qβ** | 0.28 | 0.27 | 1.00 |

Read that carefully, because it may be the most informative table we have. A site that works for one protein is *somewhat* more likely to work for another — about 5–8% of shared variance. That shared part is plausibly "is this hairpin well-formed and accessible at all", which no protein can bind without. The remaining ~92% is specificity.

This is also exactly the quantity the **design side quest** needs. "Propose sites that bind one coat protein and not the other two" means: find sites with a high `r(site, P)` for one protein and low for the others — maximise the *residual*, not the quality. Without the decomposition, a design search just returns generically sticky hairpins.
