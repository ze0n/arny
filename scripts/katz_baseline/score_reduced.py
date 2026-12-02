"""Apply the published whole-library weights to the hackathon reduced dataset.

The reduced dataset (sources/data_set/interactions.csv) is, by direct check,
the prefix=='C' subset of upstream data/Data.xlsx: row counts match exactly
(8542/8526/7995), rscore is identical to xlsx 'score' on every row once repeat
measurements are kept rather than collapsed, and edit distances and site
lengths match 100%. It contains no sequence the published model did not train
on, so everything below is IN-SAMPLE and is not a generalisation estimate.

What it can still test: the dataset README argues the two spacer contexts
(prefix C and GC) share only 0.086 of their variance, so a model trained on
the pooled contexts is capped near r = 0.29 on either one alone. The published
whole-library model IS pooled-trained. So split its predictions by prefix and
see whether the per-context correlation collapses toward 0.29 or holds near
the pooled value.
"""
import pickle

import numpy as np
import pandas as pd
import scipy.stats as stat
from tensorflow.keras.models import load_model

THRESH = 3.5


def auc(pos, s):
    p, n = s[pos], s[~pos]
    if len(p) == 0 or len(n) == 0:
        return float("nan")
    r = stat.rankdata(np.concatenate([p, n]))
    return (r[: len(p)].sum() - len(p) * (len(p) + 1) / 2) / (len(p) * len(n))


def line(tag, y, p):
    y, p = np.asarray(y, float).ravel(), np.asarray(p, float).ravel()
    ok = np.isfinite(y) & np.isfinite(p)
    y, p = y[ok], p[ok]
    if len(y) < 30:
        print(f"  {tag:22s} n={len(y)} (too few)")
        return
    pos = y > THRESH
    print(
        f"  {tag:22s} n={len(y):6d}  pearson={stat.pearsonr(p, y)[0]:7.4f}  "
        f"spearman={stat.spearmanr(p, y)[0]:7.4f}  AUC={auc(pos, p):.4f}  "
        f"binders={pos.sum():5d}"
    )


for prot in ["PP7", "MS2", "Qb"]:
    # files_creation.py builds DataForCNN in Data.xlsx row order, so the xlsx
    # columns align positionally with the encoded matrix.
    with open(f"temporary/DataForCNN_{prot}.txt", "rb") as fp:
        d = pickle.load(fp)
    X = np.asarray(d["X"], dtype=float)
    xl = pd.read_excel("data/Data.xlsx", prot).replace(np.nan, "", regex=True)
    assert len(xl) == len(X), f"{prot}: xlsx {len(xl)} vs encoded {len(X)}"

    pred = load_model(f"{prot}_model.h5").predict(X, verbose=0).ravel()
    y = pd.to_numeric(xl["score"], errors="coerce").to_numpy()
    pre = xl["prefix"].astype(str).str.upper().str.strip()

    print(f"\n===== {prot}  (published whole-library weights, pooled-trained)")
    line("pooled (all rows)", y, pred)
    for ctx in ["C", "GC"]:
        m = (pre == ctx).to_numpy()
        line(f"prefix={ctx}" + (" <- reduced set" if ctx == "C" else ""),
             y[m], pred[m])
    # the reduced set is exactly prefix==C; also report the WT-site-length slice
    L = {"PP7": 25, "MS2": 19, "Qb": 20}[prot]
    m = ((pre == "C") & (pd.to_numeric(xl["site length"], errors="coerce") == L)).to_numpy()
    line(f"prefix=C & len=={L}", y[m], pred[m])
