# H25 — for an engineer

Add `unseen_design_class` to `splits.py`: group by `design_class`, hold out whole groups up to `test_frac` of rows. 48 groups with very uneven sizes (`_combs` dominates), so sample groups to hit a row budget and **log which groups landed in test** — group choice will move ρ by more than most feature gains.

**Also drop `design_class` as a feature when splitting by it**, or the split is incoherent. Keep it as a feature on the other axes and report both: the delta between "design_class as a feature" and "design_class held out" is the leak, quantified.

Cheap, and it belongs before any feature hypothesis, because it changes the denominator every later gain is measured against.
