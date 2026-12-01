# H28 — for a biologist

The same assay, run on three proteins, did not produce three comparable numbers:

| protein | n | median | mean | sd | binders |
|---|---|---|---|---|---|
| MS2 | 8,526 | −1.68 | −4.13 | **9.9** | 683 |
| PP7 | 8,542 | −0.45 | −6.98 | **20.9** | 987 |
| Qβ | 7,995 | **+0.70** | −14.46 | **33.1** | 1,404 |

Qβ's spread is three times MS2's. Some of that is biology — QCP really does bind more of this library, and it is the least orthogonal of the three. Some of it is the dose-response fit being noisier for one protein's induction series than another's.

Either way, a Spearman correlation computed over all 25,063 rows pooled is dominated by whichever protein has the widest spread. We would be reporting a Qβ result and calling it a model.
