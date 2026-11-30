# H14 — for an engineer

`split.aptamer_cluster_dist` in {4, 8, 16}, with `split.protein_cluster_sim` as the matching
knob on the protein side. Run `--axis all` at each setting and plot the gap against the
radius.

If the curve is flat, check `cluster_hamming` is engaging at all: it falls back to cosine
clustering when sequences have unequal lengths, which silently changes the meaning of the
threshold. Log the cluster-count distribution, not just the final rho.

This is the hypothesis that defends the headline result under questioning. Expect a judge to
ask "why 8?" — this is the answer.
