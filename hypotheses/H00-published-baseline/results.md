# H00 — results

**Resolution: `tested`.** Both published models reproduce on the distributed file. The baseline
exists, and it is someone else's number.

Code: `src/arny/katz.py`, `src/arny/anatomy.py`, `scripts/replicate_katz.py`.
Raw rows: `runs/katz/katz_*.csv` (gitignored; regenerate with the commands below).

## 1. The replication, on the paper's own protocol

Random 80/20, the paper's published final hyper-parameters for the δ = C context, 3 seeds.

```bash
python scripts/replicate_katz.py --model both --axis random --seeds 0,1,2
```

| model | protein | Pearson | published | Spearman | AUC | published AUC |
|---|---|---|---|---|---|---|
| whole-library | PP7 | **0.433** | > 0.44 | 0.394 | 0.635 | > 0.59 |
| whole-library | MS2 | **0.437** | > 0.44 | 0.410 | 0.643 | > 0.59 |
| whole-library | Qβ | **0.478** | > 0.44 | 0.395 | 0.559 | > 0.59 |
| WT-specific | PP7 | 0.231 | 0.27–0.59 | 0.316 | 0.672 | — |
| WT-specific | MS2 | **0.535** | 0.27–0.59 | 0.565 | 0.806 | — |
| WT-specific | Qβ | **0.497** | 0.27–0.59 | 0.209 | 0.553 | — |

Reproduced, on roughly half the rows per protein: this release carries one of the paper's two
spacer contexts, and the two behave like different assays (r = 0.08 between them for the same
pair). The whole-library model lands within 0.02 of the published floor on two proteins and above
it on the third. WT-specific MS2 and Qβ sit inside the published range; PP7 falls below it, with
a seed spread of 0.119 / 0.291 / 0.284 that covers the published low end.

**The anatomy encoder was validated, not fitted.** `arny.anatomy` returns, for the three wild
types: PP7 upper stem 4 bp and loop 6 nt, MS2 upper stem 2 bp with a bulge and loop 4 nt, Qβ
between the two. The paper's own comparison table says PP7 ≥ 4 bp with loop 5–8 nt, MS2 exactly
2 bp with the bulge *required* and loop 4–5 nt, Qβ intermediate. The parser never saw that table.

## 2. Where the published metric misleads

On Qβ the WT-specific model reaches **Pearson 0.497 with AUC 0.553** — chance — and Spearman
0.209. Qβ has the heaviest tail of the three (sd 33.0, `rscore` down to −249), so on that protein
the paper's headline metric is carried by a handful of extreme negatives rather than by any
ability to rank. The whole-library model does not have this problem to the same degree, but its
Qβ AUC (0.559) is still its weakest.

Consequence for every later result in this repo: **report Spearman as the primary number** and
Pearson only to stay comparable with the paper. A Pearson gain on this label can be one outlier.

## 3. The generalisation gap — the result that matters

Same model, same hyper-parameters, 3 seeds, only the split changes.

```bash
python scripts/replicate_katz.py --model wl --axis random,unseen_site,unseen_design_class --seeds 0,1,2
```

Spearman:

| axis | PP7 | MS2 | Qβ |
|---|---|---|---|
| `random` — the paper's split | 0.394 | 0.410 | 0.395 |
| `unseen_site` | 0.412 | 0.409 | 0.424 |
| **`unseen_design_class`** | **0.336** | **0.227** | **0.341** |

Pearson on the same folds falls from 0.433 / 0.437 / 0.478 to **0.380 / 0.278 / 0.375**, i.e. from
"above the published floor" to well below it, and AUC falls to 0.545–0.599.

Two things, and the first is the sharper one:

**Holding out whole sites costs nothing.** 0.409–0.424 against random's 0.394–0.410. This is
structural, not a finding about biology: inside one protein's rows each `aptamer_id` occurs exactly
once, so for a per-protein model `unseen_site` *is* a random row split. The axis only carries
information for a cross-protein model, where one site appears up to three times. It is kept in the
runner with that noted, because reporting it as a generalisation axis for a per-protein model would
be wrong.

**Holding out design families costs up to 45% of the rank correlation.** MS2 goes 0.410 → 0.227.
So the model generalises to sequences it has not seen perfectly well — as long as they were
designed the same way as sequences it has seen. The published numbers rest on a split that spreads
near-identical family members across the fold, exactly as the dataset README warns.

This is the honest baseline every later hypothesis is quoted against: **Spearman 0.23–0.34 on
`unseen_design_class`**, not the 0.39–0.41 of the paper's split, and both read against the
replicate ceiling of ≈ 0.87.

## 4. What the paper does not do, and the control that followed

Both published models are per protein. There is no cross-protein model, so there is no published
number for an unseen protein, and `lopo_*` cannot be a comparison against prior work.

`arny.katz.KatzCrossCNN` is the minimal extension: one model over all three proteins, the protein
entering as its wild-type binding site encoded by the identical 9×50 scheme and passed through the
**same** convolution, so a held-out protein is described by something the model has learned to read
rather than by an index it has never seen.

Paired with it is `--model blind`: the same architecture with the protein side zeroed, so it cannot
know which protein it is predicting. That control is not optional here. On an `lopo` axis nearly
every test site also appears in training under the other two proteins, so a model can score well
from an aptamer main effect alone — "this hairpin folds and is functional" — without ever
consulting the protein.

```bash
python scripts/replicate_katz.py --model cross  --axis random,lopo_qb,lopo_ms2,lopo_pp7 --seeds 0,1,2
python scripts/replicate_katz.py --model blind  --axis random,lopo_qb,lopo_ms2,lopo_pp7 --seeds 0,1,2
```

**Run status: incomplete.** Both 3-seed sweeps were stopped by a session teardown after 5 of 12
fits each. `random` finished on all 3 seeds and `lopo_qb` on 2; `lopo_ms2` and `lopo_pp7` have one
seed each, from the earlier single-seed run. The table says which is which, and the two one-seed
cells are the ones not to lean on.

Spearman, pooled over the test rows:

| axis | seeds | cross | blind (control) | blind − cross |
|---|---|---|---|---|
| `random` | 3 | 0.393 | 0.393 | **0.000** |
| `lopo_qb` | 2 | 0.357 | 0.384 | **+0.027** |
| `lopo_ms2` | 1 | 0.352 | 0.351 | −0.001 |
| `lopo_pp7` | 1 | 0.292 | 0.374 | +0.082 |

**The control is never worse.** On `random` it is an exact tie over three seeds (cross
0.384/0.415/0.379 against blind 0.399/0.397/0.384 — the ranges overlap completely). On `lopo_qb`
the control wins on both seeds, by 0.031 and 0.022. So telling the model which protein it is
predicting, by handing it that protein's wild-type site through the shared convolution, buys
**nothing in rank correlation** — and the unseen-protein score is the aptamer main effect:
"this hairpin folds and is functional" transfers, "this hairpin is PP7-specific" does not.

**What the protein side does buy is scale, not specificity.** On `random`, 3 seeds:

| | Pearson | Spearman | AUC |
|---|---|---|---|
| cross | **0.527** | 0.393 | 0.550 |
| blind | 0.418 | 0.393 | 0.539 |

+0.109 Pearson for +0.000 Spearman. The three proteins' labels differ in spread by 3× (sd 9.9 /
20.9 / 33.1), and knowing the protein lets the model emit the right one of three scales. That
raises linear agreement and changes no ordering. On `lopo_qb` even this advantage goes (Pearson
0.397 against 0.392): a protein it has never seen is a scale it cannot have memorised. Which is
also the sharpest available warning about quoting Pearson on this dataset at all.

**What this does not license.** It is a result about *this* encoding — the wild-type site through a
weight-shared conv. ESM-2 embeddings and the published anatomy preferences are untried, and
deciding between them is [H29](../H29-leave-one-protein-out/hypothesis.md)'s job, not this one's.
The earlier reading that the cross model's `lopo` ordering matched the homology prediction
(MS2↔Qβ easier than either→PP7) is **withdrawn**: the control has `lopo_pp7` at 0.374, not last,
so that ordering was noise the protein side introduced, on one seed.

**What it does change.** The two-stage design stops being a refinement and becomes the point. If
nothing protein-specific can be learned from two proteins, then revealing a small batch of real
labels for the third is the *only* channel through which protein specificity enters the model at
all, and a label-budget curve measures exactly that channel. It also predicts where the first
gain will come from: per-protein recalibration, which is cheap, before anything that claims to
have learned preferences.

**Owed before any of this is shown to anyone:** the 7 missing fits per model, i.e. `lopo_ms2` and
`lopo_pp7` on 3 seeds and `lopo_qb` on its third, and a paired bootstrap of blind − cross on the
shared test rows rather than a difference of means.

## Read next

- [H26](../H26-length-suffix-confound/hypothesis.md) — the other baseline: is 0.23–0.34 even above length + suffix + mfe?
- [H02](../H02-shuffled-labels/hypothesis.md) — the negative control, owed after every split change
- [H29](../H29-leave-one-protein-out/hypothesis.md) — importing protein identity from outside
- [H32](../H32-replicate-noise-ceiling/hypothesis.md) — the 0.87 ceiling these numbers are read against
