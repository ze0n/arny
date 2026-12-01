---
id: H00
title: "The published Katz et al. models, reproduced, are the baseline every number is quoted against"
status: tested          # proposed | validated | rejected | tested
tier: "A"
cost: "~90s per model per axis"
patch:
  model.name: katz_wl
requires:
  - model.name
falsified_if: >
  the reproduced models land far outside the published Pearson range on the random split, which
  would mean the encoding, the hyper-parameters or the label handling is wrong and no later
  comparison against this baseline carries information
---
# H00 — The published Katz et al. models, reproduced, are the baseline

**Claim.** The two models from Katz et al. 2021 — the source of this dataset — can be reproduced
from the paper's Methods on the distributed file, and once they are, every later result has a
published number to be quoted against instead of a baseline we invented ourselves.

**Why it might be false.** The distributed file is not the paper's dataset. It carries one of two
spacer contexts and roughly half the rows per protein, `ddg` is removed, 74 malformed rows are
dropped and the MS2 wild type is corrected. Any of those could move the numbers enough that
"reproduced" is not the right word.

**What we measure.** Both models, per protein, on the paper's own protocol first — random 80/20,
their published final hyper-parameters for the δ = C context (Tables 1 and 2) — reporting Pearson
to compare with them and Spearman and AUC besides. Then the same models on the splits that do not
leak: `unseen_site` and `unseen_design_class`.

**Falsified if:** the reproduced models land far outside the published Pearson range on the random
split.

**Judging criterion it serves.** **Rigour** — the baseline is someone else's published number, not
ours, so the gap we report later cannot be manufactured by choosing a weak reference. It also
answers "a regressor trained on the data alone is a good baseline" with the strongest available
version of that regressor rather than a k-mer strawman.

## What the paper does, and where it stops

Both published models are fitted **per protein**: three separate models, three separate
hyper-parameter searches. There is no cross-protein model in the paper at all. That is exactly
where the unseen-protein question starts, and it is why [H29](../H29-leave-one-protein-out/hypothesis.md)
cannot be a comparison against the published work — there is nothing published to compare it to.

| | WT-specific | whole-library |
|---|---|---|
| subset | sites at that protein's WT length (MS2 19, Qβ 20, PP7 25 nt) | the whole library |
| input | one-hot 4×L | one-hot 4×50 over the real transcriptomic flanks, stacked on 5×50 structural context |
| model | MLP, 1–2 hidden layers, 10–40 nodes, dropout 0.2 | one conv layer (24 kernels of length 5) + one hidden layer of 45 |
| optimiser | ADAM, lr 0.001, batch 8, MSE | ADAM, lr 0.001, batch 16, MSE |
| published | Pearson 0.27–0.59 | Pearson > 0.44 each protein, AUC > 0.59 |

The five structural contexts — lower stem, bulge, upper stem, loop, no-hairpin — are reproduced in
`arny.anatomy` from the shipped `structure` column instead of being recomputed with RNAfold.

## Status

`tested` — see [results.md](results.md).

## Read next

- [results.md](results.md) — the numbers, and the one place the published metric misleads
- [H26](../H26-length-suffix-confound/hypothesis.md) — the other baseline: length + suffix + mfe
- [H29](../H29-leave-one-protein-out/hypothesis.md) — where the published work stops
