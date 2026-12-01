#!/usr/bin/env python3
"""Published weights vs weights retrained here, on identical inputs.

The upstream README's canonical step-4 command is
`--train 1 --predict 1 --createseqs 1`, which RETRAINS and overwrites the
shipped *_model.h5. So "the baseline" is ambiguous: the published weights, or
what you get re-running the published training code? This measures the gap.

Inputs are the whole-library training matrices that files_creation.py built
(temporary/DataForCNN_<prot>.txt), so this is agreement on data both model
sets have seen. It bounds how much of any downstream number is seed noise
rather than signal.

usage: python compare_weights.py WORK_DIR PUBLISHED_DIR RETRAINED_DIR
"""
import os
import pickle
import sys
import warnings

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
warnings.filterwarnings("ignore")

import numpy as np  # noqa: E402
import scipy.stats as stat  # noqa: E402
from tensorflow.keras.models import load_model  # noqa: E402

work, pub_dir, ret_dir = sys.argv[1], sys.argv[2], sys.argv[3]

POS_THRESH, NEG_THRESH = 3.5, 0.0  # the thresholds the pipeline itself uses

print(f"{'protein':8} {'n':>7} {'pearson':>8} {'spearman':>9} "
      f"{'RMSE':>8} {'pub r(y)':>9} {'ret r(y)':>9} {'binder agree':>13}")
print("-" * 78)

for prot in ("MS2", "Qb", "PP7"):
    with open(f"{work}/temporary/DataForCNN_{prot}.txt", "rb") as fh:
        data = pickle.load(fh)
    X = np.asarray(data["X"])
    y = np.asarray(list(data["Y"]), dtype=float)

    pub = load_model(f"{pub_dir}/{prot}_model.h5").predict(X, verbose=0).ravel()
    ret = load_model(f"{ret_dir}/{prot}_model.h5").predict(X, verbose=0).ravel()

    pear = stat.pearsonr(pub, ret)[0]
    spear = stat.spearmanr(pub, ret)[0]
    rmse = float(np.sqrt(np.mean((pub - ret) ** 2)))
    # each model's own fit to the measured score, for scale
    r_pub = stat.pearsonr(pub, y)[0]
    r_ret = stat.pearsonr(ret, y)[0]
    # do they call the same sequences "binder"?
    agree = float(((pub > POS_THRESH) == (ret > POS_THRESH)).mean())

    print(f"{prot:8} {len(y):>7} {pear:>8.3f} {spear:>9.3f} "
          f"{rmse:>8.2f} {r_pub:>9.3f} {r_ret:>9.3f} {agree:>12.1%}")

print()
print("pearson/spearman/RMSE  = published vs retrained, against each other")
print("pub r(y), ret r(y)     = each model vs the measured binding score")
print(f"binder agree           = same side of the pos threshold ({POS_THRESH})")
print()
print("NOTE: these are the matrices both model sets were trained on, so the")
print("r(y) columns are training fit, not generalisation. They are here only")
print("to put the published-vs-retrained gap on a comparable scale.")
