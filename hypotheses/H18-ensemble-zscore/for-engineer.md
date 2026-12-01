# H18 — for an engineer

**Knob does not exist yet.** Per-model z-scoring of predictions on the *training* fold only,
then a simple average or a ridge stack. Beware fitting the stack weights on the test fold —
that is a leak, and it is the easiest one in the whole list to commit by accident.

Free in compute once the members are cached, since it needs no refitting. Also report
between-member prediction correlation: if members correlate above ~0.95, say so and expect
no gain.

Depends on H16 and/or H10 existing first.

---

**2026-12-01, on the reveal.** Unchanged and still cheap, with one addition: per-protein z-scoring before averaging is no longer optional bookkeeping but necessary, because the three proteins' labels have sds of 9.9, 20.9 and 33.1 (H28). An ensemble that averages raw predictions across models fitted on the pooled raw target is averaging three different scales.
