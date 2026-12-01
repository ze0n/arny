# H09 — for an engineer

`features.plate_features=True` adds plate id and well row/column. The gain is measured the
same way as any other, but interpreted inverted.

If the gain is material, consider it a split constraint rather than a feature: hold out
whole plates, or include plate as a blocking factor, and re-measure the leakage gap. Do not
simply leave the feature in to inflate the metric.

Also check whether `censored` rows cluster by plate — that would indicate a read-range
problem rather than real saturation.
