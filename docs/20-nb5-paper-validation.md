# Validating Katz et al. 2021 against its own code, on sm-nb5

Run on `sm-nb5` (Amazon Linux 2023, 8 vCPU, 30 GB RAM, NVIDIA L4 unused — the
models are 9–13 k parameters and CPU beats paying the CUDA setup cost).
Upstream pinned at `e2d32bd`. Environment: RNAfold 2.8.0, Octave 10.3.0,
TensorFlow 2.15.1 / Keras 2.15.0, numpy 1.26.4.

Everything below runs the authors' code with the four dialect-only changes
documented in `scripts/katz_baseline/README.md`. Nothing is reimplemented.

## What the released weights actually are

The paper states it plainly, in the Methods sentence ending:

> we used a model trained and with hyper-parameters selected by 3-fold CV on
> the entire dataset.

`DisSeqs.TrainModel` and `WT_specific.py` both confirm it: each fits on 100 %
of rows with no split anywhere. So the nine shipped `.h5` files are
**whole-dataset models**. Any score computed from them over `Data.xlsx` is
in-sample and is *not* comparable to the held-out Pearson of Fig. 3b.

This dissolves the "published weights do not reproduce" framing in `docs/19`.
Published and locally-retrained weights are both 100 %-trained, so both are
in-sample, and the gap between them was training noise from an unseeded fit —
not evidence of a leak. **That section of `docs/19` needs rewriting.**

## Confirmed exactly

| published claim | paper | reproduced | status |
|---|---|---|---|
| binders at Rscore > 3.5, PP7 / MS2 / Qβ | 1868 / 1144 / 2624 | 1868 / 1144 / 2624 | exact |
| reduced-set binders (dataset README) | 987 / 683 / 1404 | 987 / 683 / 1404 | exact |
| whole-library AUC floor | "> 0.59" | Qβ 0.5913 (min of three) | consistent |

## Published weights, all rows, in-sample

| model | n | pearson | spearman | AUC | pred > 3.5 |
|---|---|---|---|---|---|
| PP7 whole-library | 17 177 | 0.5329 | 0.4149 | 0.6433 | **14** |
| MS2 whole-library | 17 213 | 0.6792 | 0.4865 | 0.6561 | 126 |
| Qβ whole-library | 16 041 | 0.6458 | 0.4530 | 0.5913 | 735 |
| PP7_C | 2 782 | 0.5377 | 0.4743 | 0.7147 | 270 |
| PP7_GC | 2 846 | 0.4189 | 0.3257 | 0.7041 | 292 |
| MS2_C | 1 949 | 0.7565 | 0.7195 | 0.8709 | 161 |
| MS2_GC | 2 140 | 0.8843 | 0.6319 | 0.8380 | 12 |
| Qb_C | 2 014 | 0.7259 | 0.2888 | 0.5894 | 320 |
| Qb_GC | 1 944 | 0.6692 | 0.5568 | 0.6618 | **0** |

These reproduce the previous run on different hardware to four decimals
(0.533 / 0.679 / 0.646), so prediction is deterministic.

### The models rank but do not calibrate

PP7's whole-library model puts **14 of 17 177** rows above the 3.5 binder
threshold where 1 868 truly are; `Qb_GC` predicts nothing above it at all.
Ranking is acceptable (AUC 0.64) while the predicted scale is crushed toward
the mean.

This is load-bearing for the paper's own downstream use: the cassette design of
Fig. 6a selects candidates by thresholding *predicted* scores at 3.5, which on
this calibration is nearly an empty set. It explains why the 1 M-sequence
production run yielded only 266 dual-binders.

Watch the Pearson/Spearman gaps too. `Qb_C` is 0.726 / 0.289 and `MS2_GC` is
0.884 / 0.632 — agreement carried by a handful of extremes, not by the bulk.

## Where Fig. 3b comes from, and a bug in getting there

Fig. 3b cannot come from the production scripts: they hold nothing out. It
comes from `whole_library_model_selection.py` and
`WT_specific_model_selection.py`, which upstream marks optional but which are
the only scripts that split *and* the only ones that seed — `random.seed(0)`
and `np.random.seed(0)`, so the 80/20 split is reproducible. (An earlier note
in `docs/19` claimed Fig. 3b was unreproducible; that came from grepping only
the production path and is withdrawn.)

Two defects in their final-evaluation block:

1. **The convolution is dropped.** The random-search phase builds the real
   `Conv1D` CNN and evaluates it on the held-out 20 % via
   `utiles.train_test_model`. The final block rebuilds the model as
   `Flatten → Dense` with no `Conv1D`, silently discarding the selected
   `kernels` and `ker_length`. The line printing `CNN {prot} got pearson:` is
   therefore not a CNN.
2. **It evaluates on the training portion.** That block runs `N_fold_CV1` over
   `val_X`, which is the 80 % training sample, not the held-out 20 % the paper
   describes.

So the paper-comparable number is the per-set held-out Pearson from the
random-search phase. Both are reported separately.

Shipped defaults are `Nsets = 10, Folds = 10`, while the paper describes 25
random sets and 3-fold CV. Left as shipped and flagged rather than silently
changed.

Operational hazard: both selection scripts end with
`model.save(library+'_model.h5')`, overwriting the authors' shipped weights in
the working copy. `stage3.sh` backs them up with md5s first.

## The hackathon reduced dataset contains no new data

`sources/data_set/interactions.csv` is the `prefix == 'C'` subset of upstream
`Data.xlsx`:

- row counts match exactly — 8542 PP7 / 8526 MS2 / 7995 Qβ, equal to the xlsx
  `prefix=='C'` counts;
- `rscore` is identical to xlsx `score` on **every** row. The 0.4 % that
  appeared to differ were 100 % rows whose `(seq, prefix)` key is duplicated in
  the xlsx and 100 % carry a `replicate_group`; the apparent difference was an
  artifact of collapsing repeat measurements during the join;
- `edit_dist_*` matches the xlsx `PP7`/`MS2`/`Qb` columns 100 %, and
  `site_length` matches 100 %.

Consequence: scoring it with published weights is **entirely in-sample** and
cannot support a generalisation claim. What the reduced release does add is
`aptamer_id`, `design_class` and `replicate_group` — metadata upstream never
exposed, and the only thing that makes a grouped, non-leaking split possible.

### The dataset README's r ≈ 0.29 cap does not bind this model

| protein | pooled | prefix=C (reduced set) | prefix=GC | prefix=C, WT length |
|---|---|---|---|---|
| PP7 | 0.533 | 0.554 | 0.513 | 0.355 |
| MS2 | 0.679 | 0.656 | 0.697 | 0.728 |
| Qβ | 0.646 | 0.632 | 0.660 | 0.575 |

The dataset README argues that because the two spacer contexts share only 0.086
of their variance, a pooled-trained model is capped near r = 0.29 on either
context alone. Per-context performance here equals pooled performance, so the
cap does not apply. The reason is in `files_creation.py`: the encoding is
`TSS + prefix + seq + suffix + mc` windowed to 50 nt, so **the spacer sits
inside the model's input**. The README's argument explicitly assumes a model
trained "without being told the offset"; this model is told.

Qβ at its WT length is 0.575 Pearson against 0.179 Spearman — almost entirely
outlier-driven, and not to be read as predictive skill.

## Not reproducible from this repository

The Greenleaf in-vitro comparison (r = 0.23 experimental, 0.44 single-mutant,
0.40 double, 0.17 over all 129 248) needs the external study's dataset, which
`data/` does not ship — it holds only `Data.xlsx`, `RBPs.csv`, `TSS.txt`,
`mc.txt`, `structure_matrix.mat` and a driver script. Reproducing it would need
the source study's data or this paper's Source Data file.

The paper's "non-classified" counts (0 < Rscore < 3.5: 3736 / 1460 / 4682) do
not reproduce under any rule tried — rows give 5615 / 2577 / 6900, distinct
sequences give 4254 / 2250 / 4660. The published PP7 value, 3736, is exactly
twice its own binder count of 1868, which suggests a transcription error in the
paper rather than a data problem. The binder counts themselves, which define
the 3.5 threshold used throughout, are exact.

## Status

Stage 3 — the seeded model-selection reproduction of Fig. 3b — was running when
this was written. Targets: whole-library PP7 0.44 / MS2 0.51 / Qβ 0.53;
WT-specific PP7 0.27 (Δ=C) / MS2 0.59 (Δ=C) / Qβ 0.50 (Δ=GC).
