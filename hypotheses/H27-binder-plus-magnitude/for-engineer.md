# H27 — for an engineer

13.5% of rows sit below −20 and the minimum is −249. Under L2 a single such row carries the weight of roughly 80,000 median rows. Whatever else we do, **the raw-L2 baseline is partly a tail-fitting exercise**, and that is worth knowing before we attribute its errors to features.

`model.name=two_part` fits `P(rscore > 3.5)` with logistic loss and `E[rscore | binder]` with L2 on the 12.3% of rows above threshold, then combines. Cheap.

**The trap:** 11 of the 55 replicate pairs (20%) disagree on the binder call at 3.5. The classifier's own labels are therefore ~20% unreliable near the boundary, and an AUC of 0.9 may already be at ceiling. Report it against the replicate-derived noise floor (H32), not against 1.0, and consider a three-class target: binder / non-binder / unresolved.
