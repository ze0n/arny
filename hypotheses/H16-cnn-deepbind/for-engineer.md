# H16 — for an engineer

**Knob does not exist yet.** Add `cnn` to `FITTERS` in `models.py`: one-hot (L x 4) ->
2 conv layers -> global max-pool -> dense, with the protein features concatenated after
pooling. Off by default. Then this hypothesis is just `model.name=cnn`.

Build it on a branch, merge once, never merge again — the hypothesis stays a config patch
so it still combines freely with H05, H11 and the rest.

Needs padding/truncation to a fixed length. Log the length distribution first: if aptamers
vary a lot, global max-pooling matters more than the conv stack.

---

**2026-12-01, on the reveal.** Much cheaper than planned and much better posed. Sites are 14–27 nt, so pad to 27 and the whole library is a 9,850 × 27 × 4 tensor — a DeepBind-style CNN trains in minutes on CPU, never mind GPU. Two changes to the plan: **(1)** give it the `rbp` as a conditioning input (embedding of 3) rather than training three models, and **(2)** the padding choice matters, because `site_length` is a real confound (H26) — centre-align on the loop using H24's parse rather than left-padding, or the CNN will learn length. Its learned filters are also a free interpretability figure to set against the anatomy table.
