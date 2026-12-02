"""Does buying labels for a new protein help, or only help inside families already sampled?

Run on the dataset the organisers distributed -- `sources/data_set/interactions.csv`, one spacer
context -- and nothing else. The upstream `Data.xlsx` pools both contexts, which the dataset
README says behave like different assays (r = 0.08 for the same pair), so a curve measured on the
pooled file answers a different question from the one set.

The manipulation is a single variable. Same data, same encoding, same architecture, same LOPO
checkpoint, same modes, same gradient-step budget. Only the split axis changes:

    random   N rows drawn uniformly from the new protein, scored on every remaining row of it.
             Training and test rows then share design families, and rows inside a family are
             near-identical -- the README calls `design_class` "a strong feature and a strong
             leak".
    family   ~30% of the new protein's rows held out by `design_class` BEFORE anything is drawn;
             N drawn from the rest; scored only on the held-out families.

If `family` stays flat where `random` rises, the gain is interpolation inside sampled families,
and a design tool -- which exists to propose sequences unlike those already measured -- cannot
count on it.

Four ways to spend the N rows, cheapest in parameters first, as in the transfer notebook:

    probe    the final Dense(1) only
    head     Dense(45) + Dense(1), convolution frozen
    full     everything, lr 1e-4
    scratch  everything, random init -- the no-transfer control

    python scripts/katz_baseline/stageE_split_axis.py
    KATZ_SMOKE=1 python scripts/katz_baseline/stageE_split_axis.py     # minutes, meaningless

Architecture and optimiser are the paper's published whole-library values (Table 2): 24 kernels
of length 5, one hidden layer of 45, ADAM at 1e-3, batch 16, MSE -- the same ones
`src/arny/katz.py` uses, so this is comparable with the rest of the repo.
"""
from __future__ import annotations

import math
import os
import random
import sys
import time

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")      # CPU: the model is ~12k parameters

import numpy as np
import pandas as pd
import scipy.stats as st
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "src"))
from arny import katz as K                                      # noqa: E402

DATA = os.path.join(REPO, "sources", "data_set", "interactions.csv")
OUTDIR = os.path.join(REPO, "results", "katz_transfer")

PROTEINS = ["PP7", "MS2", "Qb"]
BINDER_THRESH = K.BINDER_THRESHOLD
CLIP = (-20.0, 50.0)
ARCH = dict(kernels=K.KATZ_WL_HP["kernel_number"], ker_length=K.KATZ_WL_HP["kernel_length"],
            neurons=K.KATZ_WL_HP["nodes"][0], epochs=K.KATZ_WL_HP["epochs"], batch=16)

SMOKE = os.environ.get("KATZ_SMOKE", "") == "1"
N_GRID = [50, 500] if SMOKE else [50, 200, 500, 1000, 2000]
MODES = ["probe", "scratch"] if SMOKE else ["probe", "head", "full", "scratch"]
SEEDS = [0] if SMOKE else [0, 1, 2]
STEP_BUDGET = 60 if SMOKE else 1500
TEST_FRAC = 0.30


def set_seed(s):
    random.seed(s); np.random.seed(s); tf.random.set_seed(s)


def build_cnn(in_shape, lr=None):
    m = keras.Sequential([
        layers.Conv1D(ARCH["kernels"], ARCH["ker_length"], padding="valid", activation="relu",
                      input_shape=in_shape, name="conv"),
        layers.Flatten(name="flat"),
        layers.Dense(ARCH["neurons"], activation="relu", name="hidden"),
        layers.Dense(1, activation="linear", name="out"),
    ])
    m.compile(optimizer=keras.optimizers.Adam(learning_rate=lr or 1e-3), loss="mse")
    return m


def auc_rank(y_bin, y_score):
    y_bin = np.asarray(y_bin, dtype=bool)
    npos, nneg = int(y_bin.sum()), int((~y_bin).sum())
    if npos == 0 or nneg == 0:
        return np.nan
    r = st.rankdata(np.asarray(y_score, dtype=float))
    return (r[y_bin].sum() - npos * (npos + 1) / 2) / (npos * nneg)


def metrics(y_true, y_pred):
    y_true = np.asarray(y_true, float).ravel()
    y_pred = np.asarray(y_pred, float).ravel()
    ok = np.isfinite(y_true) & np.isfinite(y_pred)
    y_true, y_pred = y_true[ok], y_pred[ok]
    if len(y_true) < 10 or np.std(y_pred) == 0:
        return dict(n=len(y_true), spearman=np.nan, pearson_clip=np.nan, auc=np.nan)
    return dict(n=len(y_true),
                spearman=st.spearmanr(y_true, y_pred).statistic,
                pearson_clip=st.pearsonr(np.clip(y_true, *CLIP), np.clip(y_pred, *CLIP)).statistic,
                auc=auc_rank(y_true > BINDER_THRESH, y_pred))


def epochs_for(n, batch=ARCH["batch"], budget=STEP_BUDGET):
    return int(min(400, max(20, math.ceil(budget / max(1, math.ceil(n / batch))))))


def load():
    """One row per (site, protein), replicates collapsed by median, encoded 50 x 9."""
    df = pd.read_csv(DATA)
    agg = df.groupby(["aptamer_id", "rbp"], as_index=False).agg(
        rscore=("rscore", "median"), aptamer_rna=("aptamer_rna", "first"),
        structure=("structure", "first"), design_class=("design_class", "first"))
    X, Y, FAM = {}, {}, {}
    for p in PROTEINS:
        s = agg[agg.rbp == p].reset_index(drop=True)
        # (N, 9, 50) from arny.katz -> Keras Conv1D wants (N, steps, channels)
        X[p] = np.transpose(K.encode_whole_library(s.aptamer_rna.tolist(),
                                                   s.structure.tolist()), (0, 2, 1))
        Y[p] = s.rscore.to_numpy(dtype="float32")
        FAM[p] = s.design_class.to_numpy()
        print(f"  {p:4s} rows={len(Y[p]):5d}  families={pd.unique(FAM[p]).size:3d}  "
              f"binders={int((Y[p] > BINDER_THRESH).sum()):4d}  X={X[p].shape}")
    return X, Y, FAM


def family_split(fam, seed):
    rng = np.random.default_rng(seed)
    fams = rng.permutation(pd.unique(fam))
    held, acc = set(), 0
    for f in fams:
        if acc >= TEST_FRAC * len(fam):
            break
        held.add(f)
        acc += int((fam == f).sum())
    mask = np.isin(fam, list(held))
    return np.flatnonzero(~mask), np.flatnonzero(mask)


def finetune(Xp, Yp, idx_train, mode, base_path, seed):
    set_seed(1000 + seed)
    if mode == "scratch":
        mdl = build_cnn(Xp.shape[1:], lr=1e-3)
    else:
        mdl = keras.models.load_model(base_path, compile=False)
        trainable = {"probe": ("out",), "head": ("hidden", "out")}.get(mode)
        lr = {"probe": 1e-2, "head": 1e-3}.get(mode, 1e-4)
        for lyr in mdl.layers:
            lyr.trainable = True if trainable is None else (lyr.name in trainable)
        mdl.compile(optimizer=keras.optimizers.Adam(learning_rate=lr), loss="mse")
    mdl.fit(Xp[idx_train], Yp[idx_train], epochs=epochs_for(len(idx_train)),
            batch_size=ARCH["batch"], verbose=0)
    return mdl


def main():
    print("SMOKE -- results are not meaningful" if SMOKE else "full run")
    print(f"data: {DATA}")
    X, Y, FAM = load()
    os.makedirs(OUTDIR, exist_ok=True)
    t0 = time.time()

    # one LOPO checkpoint per held-out protein, trained on the other two. Reused across seeds,
    # exactly as the transfer notebook reuses a single lopo_*.h5: the variation under study is
    # the subsample, not the backbone.
    bases = {}
    for tgt in PROTEINS:
        src = [p for p in PROTEINS if p != tgt]
        Xtr = np.concatenate([X[p] for p in src])
        ytr = np.concatenate([Y[p] for p in src])
        set_seed(0)
        mdl = build_cnn(Xtr.shape[1:])
        mdl.fit(Xtr, ytr, epochs=2 if SMOKE else ARCH["epochs"],
                batch_size=ARCH["batch"], verbose=0)
        p0 = os.path.join(OUTDIR, f"lopo_orgdata_{tgt}.h5")
        mdl.save(p0)
        bases[tgt] = p0
        zs = metrics(Y[tgt], mdl.predict(X[tgt], verbose=0, batch_size=512).ravel())
        print(f"  LOPO {tgt:4s} trained on {'+'.join(src)}  zero-shot rho={zs['spearman']:+.4f} "
              f"auc={zs['auc']:.4f}  [{time.time()-t0:.0f}s]")
        keras.backend.clear_session()

    rows = []
    for tgt in PROTEINS:
        Xp, Yp, fam = X[tgt], Y[tgt], FAM[tgt]
        for seed in SEEDS:
            order = np.random.default_rng(10_000 + seed).permutation(len(Yp))
            pool, test = family_split(fam, 20_000 + seed)
            for n in N_GRID:
                for axis in ("random", "family"):
                    if axis == "random":
                        tr = order[:n]
                        te = np.setdiff1d(np.arange(len(Yp)), tr)
                    else:
                        if n > len(pool):
                            continue
                        tr = np.random.default_rng(30_000 + seed * 97 + n).choice(
                            pool, size=n, replace=False)
                        te = test
                    for mode in MODES:
                        mdl = finetune(Xp, Yp, tr, mode, bases[tgt], seed)
                        m = metrics(Yp[te],
                                    mdl.predict(Xp[te], verbose=0, batch_size=512).ravel())
                        rows.append(dict(protein=tgt, axis=axis, N=n, mode=mode, seed=seed,
                                         n_pool=len(pool), n_test=len(te), **m))
                        keras.backend.clear_session()
            print(f"  {tgt} seed={seed} done [{time.time()-t0:.0f}s]")

    out = pd.DataFrame(rows)
    path = os.path.join(OUTDIR, "F_split_axis_orgdata.csv")
    out.to_csv(path, index=False)
    print(f"\ntotal {time.time()-t0:.0f}s, {len(out)} runs -> {path}")

    print("\n=== Spearman, mean over seeds ===")
    print(out.pivot_table(index=["protein", "N"], columns=["axis", "mode"],
                          values="spearman", aggfunc="mean").round(3).to_string())
    print("\n=== best mode at the smallest and largest budget, per axis ===")
    for tgt in PROTEINS:
        for axis in ("random", "family"):
            s = out[(out.protein == tgt) & (out.axis == axis)]
            if s.empty:
                continue
            lo = s[s.N == s.N.min()].groupby("mode").spearman.mean().max()
            hi = s[s.N == s.N.max()].groupby("mode").spearman.mean().max()
            print(f"  {tgt:4s} {axis:7s}  N={s.N.min():5d} {lo:+.3f}  ->  "
                  f"N={s.N.max():5d} {hi:+.3f}   gain {hi - lo:+.3f}")


if __name__ == "__main__":
    sys.exit(main())
