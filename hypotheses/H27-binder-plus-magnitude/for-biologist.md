# H27 — for a biologist

`rscore` is a log-likelihood ratio built from a dose-response series: the regression slope, the R² and the spread over the three highest induction bins, scored against a positive-control Gaussian and a negative-control one. It is unbounded below, and the file bottoms out at **−249** against a median of −0.86.

A very negative `rscore` does not mean *weak binding*. It means that as more coat protein was induced, the reporter got **brighter** — the opposite of repression. That is a different event from "nothing happened": a toxic construct, a misfolded site sequestering something, a dose-response that ran the wrong way.

And the tail is not spread evenly. Share of rows below −20:

| design family | MS2 | PP7 | Qβ |
|---|---|---|---|
| ms2_ | 11% | 18% | **35%** |
| pp7_ | 6% | 9% | 24% |
| qb_ | 4% | 6% | 11% |

Structured like that, it is not noise. Something about Qβ induction against MS2-family sites goes systematically wrong, and an L2 loss will spend most of its gradient explaining it.
