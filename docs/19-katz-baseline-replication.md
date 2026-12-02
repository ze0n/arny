# 19 — Replicating Katz et al. by running their own code

Ran <https://github.com/OrensteinLab/SynRBPbind> (commit `e2d32bd`, files dated 2020-07-01)
as published, on `ubu-r7`. No hypotheses, no splits of ours, no reinterpretation of the
label. The only question: **what does the published pipeline actually do when you run it?**

How to reproduce, and the four changed lines, are in
[`scripts/katz_baseline/README.md`](../scripts/katz_baseline/README.md). Submodule at
`external/SynRBPbind`. Artifacts under `runs/katz_published_baseline/` (gitignored).

## It runs

All four non-optional steps of the upstream README complete, and produce the six files it
promises. Nothing in the pipeline is vapour.

| step | upstream script | result |
|---|---|---|
| 1 | `files_creation.py` | 18 intermediates; ~17k examples per protein, `(50, 9)` inputs |
| 4 | `whole_library.py --train 1 --predict 1 --createseqs 1` | 3 CNNs trained, 1,850,094 mutants enumerated, scored — **1m56s total** |
| 5 | `WT_specific.py` | 6 WT-specific models trained, all-SNP predictions written |
| 6 | `create_single_double_binders.py` | double- and single-binder sequence lists |

Substitutions forced by this box: Octave 10.3 for MATLAB (no licence), python 3.10 for
3.6 (EOL), TF 2.15.1/Keras 2 (Keras 2 reads the authors' `.h5`; Keras 3 does not),
ViennaRNA 2.8.0. CPU only. Details and justification in the scripts README.

The sequence enumeration is exactly the combinatorics it should be — `C(L,d)·3^d` over
L ∈ {19, 20, 25} and d ∈ {3, 4}, totalling 1,850,094 — so `CreateSeqs` is correct.

## The finding that matters: the published weights do not reproduce

The upstream README's own canonical step-4 command is `--train 1 --predict 1
--createseqs 1`. **That retrains and overwrites the shipped `*_model.h5`.** So "the Katz
baseline" is two different things, and they disagree.

Published weights vs a fresh 40-epoch retrain from the shipped data, both scored on the
identical matrices `files_creation.py` builds:

| protein | n | pearson(pub, ret) | spearman | RMSE | pub r(y) | retrained r(y) | same binder call |
|---|---|---|---|---|---|---|---|
| MS2 | 17,213 | 0.820 | 0.602 | 4.17 | 0.679 | **0.780** | 97.9% |
| Qb  | 16,041 | 0.842 | 0.684 | 12.07 | 0.646 | **0.748** | 84.2% |
| PP7 | 17,177 | 0.802 | 0.560 | 7.91 | 0.533 | **0.696** | 91.0% |

Two things to take from this:

1. **The shipped weights fit the shipped data *worse* than a fresh retrain does** — on the
   very data both were fit to (`r(y)` 0.53–0.68 vs 0.70–0.78). A model should not lose to a
   reimplementation on its own training set. The most likely reading is that the published
   weights were trained on something other than exactly what `Data.xlsx` +
   `structure_matrix.mat` reconstructs — a different cut, different preprocessing, or an
   earlier revision of the data.
2. **Rank agreement between the two is weak: Spearman 0.56–0.68**, well below their Pearson.
   Agreement is carried by the extremes; the middle of the range is close to noise. Since
   the design step thresholds on *predicted score* (>3.5 binder, <0 non-binder), up to 16%
   of sequences change binder status depending on which weights you use.

### This is not an input-alignment artifact

`files_creation.py` pairs `Data.xlsx` row *i* with `structure_matrix.mat` cell *i* and never
checks. If that pairing were off, the published model would look bad for reasons having
nothing to do with the weights. It is not off:

- row counts match exactly (PP7 17,177 / MS2 17,213 / Qb 16,041);
- the structure matrix width equals the site length for **100%** of rows, in all three sheets;
- re-folding each site with RNAfold and checking that every column the matrix calls "loop"
  is genuinely unpaired agrees for 94.0–99.7% of rows (the residue is expected — the
  published structures were folded in a slightly different context/version).

So the encoding reconstructed here is the right one, and the gap is in the weights.

## Other real behaviour, found by running it

- **26% of mutant sequences have no parseable hairpin.** On a 50,000-sequence batch,
  12,855 fell through to the all-`N` structure row. For those the CNN's five structure
  channels carry no information and it is a sequence-only model. This is a property of the
  method, not a bug.
- **`SampleSize = 2_000_000` — the `DisSeqs` class default, i.e. the production setting —
  cannot run with the README's distances.** `CreateRandomIndexes2` draws `SampleSize/3`
  per length group, but the L=19 group holds only 340,119 sequences at d ∈ {3,4}, so
  `random.sample` raises *Sample larger than population*. The ceiling is 1,020,357. The
  2M default only works with the class's own `Distances=[3,4,5,6,7]`, which would require
  enumerating ~10⁹ sequences. The production run here used 1,000,000.
- **The shipped WT-specific weights are dead files.** The repo ships `MS2_C_model.h5`;
  `WT_specific.py` loads `'{prot}_{cgc}.h5'` = `MS2_C.h5`. The names never match, so
  `--train 0` cannot work and the published WT-specific weights are unreachable by the
  published script.
- **`utiles.N_fold_CV` raises** — it calls `np.std()` with no argument. Nothing in the
  non-optional path reaches it; `N_fold_CV1` is the working copy.
- **Both `*_model_selection.py` hard-code `proteins = [proteins[0]]`**, flagged
  `#TODO for check the code`, then override from `argv`.
- **README flags are wrong**: documented `--mind`/`--maxd`, actual `--mindist`/`--maxdist`.
- **`Struct.m` is only correct for a fixed-length batch** — it takes `L` from the first
  sequence and applies it to all. True in the real pipeline (one length per file, batches
  never span files), but it will silently truncate if that ever changes.

## What this means for us

- **Quote the baseline as "retrained from published code", not "published model".** They
  are measurably different, and the retrain is the stronger and the reproducible one.
- **Any comparison on the thresholded design task inherits ≥8–16% label churn** from the
  weight choice alone. That is the floor any claimed improvement has to clear.
- **The structure channel is absent for a quarter of the design space.** A model that
  handles the no-hairpin case explicitly has obvious room, and the baseline cannot tell
  those cases apart from genuinely unstructured ones.
