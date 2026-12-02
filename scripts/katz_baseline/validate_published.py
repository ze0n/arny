"""Score the authors' shipped weights on the matrices the pipeline builds.

The paper (Methods, and the sentence ending "we used a model trained and with
hyper-parameters selected by 3-fold CV on the entire dataset") says the shipped
.h5 files were fit on 100% of the rows. DisSeqs.TrainModel and WT_specific.py
confirm it: neither holds anything out. So the numbers here are IN-SAMPLE and
are NOT comparable to the held-out Pearson of Fig. 3b. What they validate is
that the encoding, the structure channels and the weight files all load and
line up -- if the one-hot layout or the 5 structure rows were wrong, these
would collapse.

Fig. 3b is reproduced separately by the seeded *_model_selection.py scripts.
"""
import pickle
import sys

import numpy as np
import pandas as pd
import scipy.stats as stat
from tensorflow.keras.models import load_model

THRESH = 3.5  # the paper's binder threshold: pos-control mean minus one sd
PROTS = ["PP7", "MS2", "Qb"]


def auc(y_true_pos, scores):
    """Rank-based AUC, no sklearn dependency."""
    pos = scores[y_true_pos]
    neg = scores[~y_true_pos]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    r = stat.rankdata(np.concatenate([pos, neg]))
    return (r[: len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def report(tag, y, p):
    y = np.asarray(y, dtype=float).ravel()
    p = np.asarray(p, dtype=float).ravel()
    ok = np.isfinite(y) & np.isfinite(p)
    y, p = y[ok], p[ok]
    pos = y > THRESH
    print(
        f"  {tag:18s} n={len(y):6d}  pearson={stat.pearsonr(p, y)[0]:.4f}  "
        f"spearman={stat.spearmanr(p, y)[0]:.4f}  AUC={auc(pos, p):.4f}  "
        f"binders(y>{THRESH})={pos.sum():5d}  pred>{THRESH}={(p > THRESH).sum():5d}"
    )


print("=== whole-library models: published weights, all rows, IN-SAMPLE")
for prot in PROTS:
    with open(f"temporary/DataForCNN_{prot}.txt", "rb") as fp:
        d = pickle.load(fp)
    X = np.asarray(d["X"], dtype=float)
    model = load_model(f"{prot}_model.h5")
    print(f"{prot}: X={X.shape}  model.input={model.input_shape}")
    report(f"{prot} whole-lib", d["Y"], model.predict(X, verbose=0))

print()
print("=== WT-specific models: published weights, all rows, IN-SAMPLE")
for prot in PROTS:
    for cgc in ["C", "GC"]:
        with open(f"temporary/DataForFC_{prot}_{cgc}.txt", "rb") as fp:
            d = pickle.load(fp)
        X = np.asarray(d["X"], dtype=float)
        # upstream WT_specific.py loads '{prot}_{cgc}.h5'; the repo ships
        # '{prot}_{cgc}_model.h5'. The names never match -- use what ships.
        model = load_model(f"{prot}_{cgc}_model.h5")
        report(f"{prot}_{cgc}", d["Y"], model.predict(X, verbose=0))
