# H06 — for an engineer

`data.y_transform=rank` maps y to its percentile before fitting. Spearman is already
rank-based, so a gain means the squared-error loss was being dragged around by saturated
extremes, not that the metric got easier.

**Do not compare RMSE across this hypothesis.** `y_transform` changes the units of y, so
`rmse` is not commensurable with H01 — and `report.py --compare` will refuse the pair outright
because `y_true` disagrees between the two prediction files. Compare rho only, and on the
same seeds.

The alternative treatment of the same problem is H12, which keeps the raw scale and models
the saturation explicitly instead of transforming it away.
