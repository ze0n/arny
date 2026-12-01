# H06 — for a biologist

`rscore` is not a measurement in any natural unit. It is a score built from a dose-response series: induce the coat protein at six concentrations, sort cells into eight fluorescence bins, summarise the variant's response by its slope, its R² and its spread over the three strongest induction levels, then ask how much more that summary looks like a positive control than a negative one. The answer is a log-likelihood ratio, and a log-likelihood ratio has no bounds.

It shows. The median is −0.86, the 1st percentile is −113, and the minimum is **−249**. The top is +42.7. Thirteen and a half per cent of all rows sit below −20.

A squared-error loss treats distance as meaning. One row at −249 is, to a least-squares fit, worth about eighty thousand rows at the median. So a model fitted that way spends nearly all its effort on the handful of variants whose assay went most badly wrong, and almost none on the distinction we actually care about: which sites bind and how strongly.

Ranking throws away the magnitudes and keeps the order. For a question of the form "which sites should I put in my cassette", the order is the whole answer. The cost is that we can no longer say *how much* better one site is than another — and if the magnitudes carry real information about those failed assays, **H27** is the hypothesis that keeps them instead of discarding them.
