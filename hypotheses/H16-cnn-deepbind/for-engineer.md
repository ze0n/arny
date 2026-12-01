# H16 — for an engineer

**Knob does not exist yet.** Add `cnn` to `FITTERS` in `models.py`: one-hot (L x 4) ->
2 conv layers -> global max-pool -> dense, with the protein features concatenated after
pooling. Off by default. Then this hypothesis is just `model.name=cnn`.

Build it on a branch, merge once, never merge again — the hypothesis stays a config patch
so it still combines freely with H05, H11 and the rest.

Needs padding/truncation to a fixed length. Log the length distribution first: if aptamers
vary a lot, global max-pooling matters more than the conv stack.
