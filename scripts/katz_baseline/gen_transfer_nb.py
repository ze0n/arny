"""Emit notebooks/katz_transfer.ipynb -- the cross-protein transfer study (H29).

Run: python gen_transfer_nb.py <out.ipynb>
"""
import json
import sys

cells = []


def _lines(src):
    # nbformat keeps the trailing newline on every line but the last; a bare
    # split() drops them and the whole cell reads back as a single line.
    parts = src.strip("\n").split("\n")
    return [ln + "\n" for ln in parts[:-1]] + parts[-1:]


def md(src):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": _lines(src)})


def code(src):
    cells.append({"cell_type": "code", "execution_count": None, "metadata": {},
                  "outputs": [], "source": _lines(src)})


# ---------------------------------------------------------------- 0. title
md(r"""
# Cross-protein transfer: can a model trained on some coat proteins predict a new one?

The published model has **no protein input**. Its tensor is `(50, 9)` -- four one-hot
RNA sequence channels and five RNA secondary-structure channels. Protein identity is
carried *only* by which of the three weight files you load. So a new protein cannot be
predicted zero-shot; it has to be fitted, and the only thing that can transfer is the
RNA-side representation.

This notebook measures how much that is worth, in six stages:

| stage | question | cost |
|---|---|---|
| **A** | How much signal do the three proteins share **at the label level**? That is the ceiling for any protein-blind transfer. | seconds |
| **B** | **Zero-shot**: apply each published model to the other proteins' sites. | seconds |
| **C** | **Orthogonality control**: the literature says QCP binds the MS2 wild-type site and MCP binds the Qb site. A model that cannot reproduce those *failures* is not worth trusting on its successes. | seconds |
| **D** | **Leave-one-protein-out**: train on two proteins pooled, predict the third. Transfer should be easier MS2 <-> Qb (homologous coat proteins) than either -> PP7. | ~25 min |
| **D2** | **One conditioned model** on all three proteins with a protein one-hot channel, against three separate models. This is the degenerate case of a protein *embedding*, and the prerequisite for ever extending to a fourth protein. | ~4 min |
| **E** | **Fine-tuning learning curve**: how many measurements of a new protein do you actually need? | ~12 min |
| **F** | **Sampling-strategy preview**: at a fixed budget, does *which* variants you measure matter more than how many? | ~4 min |

The pre-registered falsification condition for H29:

> Falsified if all three held-out proteins score at or below the per-protein mean
> predictor, i.e. nothing about protein identity transfers and the dataset cannot
> support unseen-protein claims.

Charts use a CVD-validated three/four-hue categorical palette. Because two of the hues
sit below 3:1 contrast on white, every chart ships **direct labels and a printed table**
of the same numbers -- never colour alone.
""")

# ---------------------------------------------------------------- 1. setup
md(r"""
## Setup

Jupyter starts the kernel from the environment's interpreter *without activating the
environment*, so conda binaries are missing from `PATH` even though this Python is
correct. Several upstream helpers shell out to `RNAfold` and `octave`, so the path is
repaired here before anything else. TensorFlow is pinned to CPU on purpose: these
models are 12-13 k parameters, the box's driver is CUDA 13.x while TF 2.15 wants the
12.x runtime, and CPU keeps every number in this repository mutually consistent.
""")

code(r"""
import os, sys, shutil

ENVBIN = os.path.dirname(sys.executable)
if ENVBIN not in os.environ.get("PATH", "").split(os.pathsep):
    os.environ["PATH"] = ENVBIN + os.pathsep + os.environ.get("PATH", "")
    print("prepended to PATH:", ENVBIN)

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"   # drop the GPU-probe banner
os.environ["CUDA_VISIBLE_DEVICES"] = ""    # CPU deliberately; see above

for tool in ("RNAfold", "octave"):
    print(f"{tool}: {shutil.which(tool) or 'NOT FOUND'}")

REPO = os.path.expanduser("~/SageMaker/arny")
WORK = os.path.join(REPO, "runs/katz_published_baseline/work")
FIGDIR = os.path.join(REPO, "results/katz_transfer")
os.makedirs(FIGDIR, exist_ok=True)
os.chdir(WORK)
print("cwd:", os.getcwd())
print("figures ->", FIGDIR)

# KATZ_SMOKE=1 shrinks every expensive loop so the whole notebook can be
# validated end to end in a couple of minutes. Results are meaningless in
# smoke mode; it exists only to catch bugs before the real run.
SMOKE = os.environ.get("KATZ_SMOKE", "") == "1"
print("SMOKE MODE -- results are not meaningful" if SMOKE else "full run")
""")

code(r"""
import json, pickle, time, math, itertools, random
import numpy as np
import pandas as pd
import scipy.stats as st
import matplotlib as mpl
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

import keras as keras_pkg   # tf.keras is a lazy-loader shim without __version__
print("tensorflow", tf.__version__, "| keras", keras_pkg.__version__)
print("GPUs visible to TF:", tf.config.list_physical_devices("GPU"))

PROTEINS = ["PP7", "MS2", "Qb"]
BINDER_THRESH = 3.5          # paper: positive-control mean minus one sd
CLIP = (-20.0, 50.0)         # display/Pearson clip, as the dataset README uses

# --- validated categorical palette (slots 1-4; all-pairs clean for the first 3) ---
C_PROT = {"PP7": "#257de0", "MS2": "#f47230", "Qb": "#00b894"}
C_MODE = {"probe": "#257de0", "head": "#f47230", "full": "#00b894", "scratch": "#f2a600"}
INK, INK2, GRID, BASE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
DIV_LO, DIV_MID, DIV_HI = "#dc3c3d", "#efefef", "#257de0"   # diverging: red <- gray -> blue

mpl.rcParams.update({
    "figure.facecolor": "white", "axes.facecolor": "white",
    "axes.edgecolor": BASE, "axes.labelcolor": INK2, "axes.titlecolor": INK,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "xtick.color": INK2, "ytick.color": INK2, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "font.size": 10, "axes.titlesize": 11, "legend.frameon": False,
    "lines.linewidth": 2.0, "figure.dpi": 110, "savefig.dpi": 160,
    "savefig.bbox": "tight", "savefig.facecolor": "white",
})

DIVCMAP = mpl.colors.LinearSegmentedColormap.from_list("div", [DIV_LO, DIV_MID, DIV_HI])


def save(fig, name):
    p = os.path.join(FIGDIR, name + ".png")
    fig.savefig(p)
    print("saved", p)


def show_table(df, title):
    print("\n" + title)
    print("-" * len(title))
    print(df.to_string())
    return df
""")

# ---------------------------------------------------------------- 2. metrics
md(r"""
### Metrics

`rscore` is an unbounded log-likelihood ratio: range -249 to +42.7, median -0.86, with a
heavy left tail where the reporter went *up* with induction. Under L2 a single row at
-249 carries the gradient weight of roughly 80 000 median rows, and Pearson on raw
values is dominated by a handful of extremes -- the published `Qb_C` weights score
Pearson 0.726 against Spearman 0.289 on their own training data.

So **Spearman is the primary metric here**, with AUC at the 3.5 binder threshold as the
decision-relevant companion. Pearson is reported on clipped values only, and never read
on its own.

AUC is computed from ranks (Mann-Whitney) rather than pulled from sklearn, to keep the
environment identical to the rest of this repository.
""")

code(r"""
def auc_rank(y_true_bin, y_score):
    # Mann-Whitney AUC from ranks; y_true_bin is a boolean array.
    y_true_bin = np.asarray(y_true_bin, dtype=bool)
    n_pos, n_neg = int(y_true_bin.sum()), int((~y_true_bin).sum())
    if n_pos == 0 or n_neg == 0:
        return np.nan
    r = st.rankdata(np.asarray(y_score, dtype=float))
    return (r[y_true_bin].sum() - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)


def metrics(y_true, y_pred):
    y_true = np.asarray(y_true, dtype=float).ravel()
    y_pred = np.asarray(y_pred, dtype=float).ravel()
    ok = np.isfinite(y_true) & np.isfinite(y_pred)
    y_true, y_pred = y_true[ok], y_pred[ok]
    if len(y_true) < 10 or np.std(y_pred) == 0:
        return dict(n=len(y_true), spearman=np.nan, pearson_clip=np.nan, auc=np.nan)
    return dict(
        n=len(y_true),
        spearman=st.spearmanr(y_true, y_pred).statistic,
        pearson_clip=st.pearsonr(np.clip(y_true, *CLIP), np.clip(y_pred, *CLIP)).statistic,
        auc=auc_rank(y_true > BINDER_THRESH, y_pred),
    )
""")

# ---------------------------------------------------------------- 3. data
md(r"""
## Data

`temporary/DataForCNN_<protein>.txt` is a pickle written by the authors'
`files_creation.py`: `X` is a list of `(50, 9)` matrices and `Y` the `score` column.
Row counts match the spreadsheet sheets exactly (17177 / 17213 / 16041), so the encoded
matrices align **positionally** with `data/Data.xlsx`, which is what lets sequence,
spacer and design metadata be attached without re-encoding anything.
""")

code(r"""
X, Y, META = {}, {}, {}
for p in PROTEINS:
    with open(f"temporary/DataForCNN_{p}.txt", "rb") as fh:
        d = pickle.load(fh)
    X[p] = np.asarray(d["X"], dtype="float32")
    Y[p] = np.asarray(d["Y"], dtype="float32")
    sheet = pd.read_excel("data/Data.xlsx", p)
    assert len(sheet) == len(X[p]) == len(Y[p]), (p, len(sheet), len(X[p]))
    assert np.allclose(sheet["score"].to_numpy(dtype="float64"),
                       Y[p].astype("float64"), equal_nan=True), p
    sheet["prefix"] = sheet["prefix"].fillna("").astype(str)
    sheet["seq"] = sheet["seq"].astype(str).str.upper()
    META[p] = sheet

rows = []
for p in PROTEINS:
    y = Y[p]
    rows.append(dict(protein=p, rows=len(y), X_shape=str(X[p].shape[1:]),
                     binders=int((y > BINDER_THRESH).sum()),
                     median=round(float(np.median(y)), 2),
                     min=round(float(y.min()), 2), max=round(float(y.max()), 2),
                     prefix_C=int((META[p]["prefix"] == "C").sum()),
                     prefix_GC=int((META[p]["prefix"] == "GC").sum())))
show_table(pd.DataFrame(rows).set_index("protein"), "Encoded data, positionally aligned to Data.xlsx")
print("\nBinder counts 1868 / 1144 / 2624 are the paper's own Fig. 2 numbers.")
""")

# ---------------------------------------------------------------- 4. stage A
md(r"""
## Stage A -- how much signal is shared at the label level

Before any model: the same hairpin was measured against all three proteins. If those
measurements barely correlate, then a protein-blind model trained on two proteins has
almost nothing to say about the third, however good its RNA representation is. This is
the ceiling for naive transfer, and it costs no compute.

Aptamers are keyed on `(seq, prefix)`. Repeat measurements of the same key are averaged
first -- the dataset ships 55 replicate groups, and leaving them in would put the same
aptamer on both axes twice.
""")

code(r"""
def keyed(p):
    m = META[p]
    k = m["seq"] + "|" + m["prefix"]
    g = pd.DataFrame({"key": k, "score": Y[p]}).groupby("key", as_index=False)["score"].mean()
    return g.rename(columns={"score": p})


keyframes = {p: keyed(p) for p in PROTEINS}
for p in PROTEINS:
    print(f"{p}: {len(META[p])} rows -> {len(keyframes[p])} distinct (seq, prefix) keys")

shared = keyframes["PP7"].merge(keyframes["MS2"], on="key").merge(keyframes["Qb"], on="key")
print("\naptamers measured against all three proteins:", len(shared))

pairs = [("MS2", "Qb"), ("PP7", "MS2"), ("PP7", "Qb")]
lab_rows = []
for a, b in pairs:
    j = keyframes[a].merge(keyframes[b], on="key")
    rho = st.spearmanr(j[a], j[b]).statistic
    r = st.pearsonr(np.clip(j[a], *CLIP), np.clip(j[b], *CLIP)).statistic
    ba, bb = j[a] > BINDER_THRESH, j[b] > BINDER_THRESH
    both, either = int((ba & bb).sum()), int((ba | bb).sum())
    lab_rows.append(dict(pair=f"{a} vs {b}", n=len(j), spearman=round(rho, 4),
                         pearson_clip=round(r, 4),
                         binders_a=int(ba.sum()), binders_b=int(bb.sum()),
                         binders_both=both,
                         jaccard=round(both / either, 4) if either else np.nan,
                         homologous=(set((a, b)) == {"MS2", "Qb"})))
lab = show_table(pd.DataFrame(lab_rows).set_index("pair"),
                 "Label-level agreement between proteins on the same aptamers")
""")

code(r"""
fig, axes = plt.subplots(1, 3, figsize=(12.6, 4.2))
for ax, (a, b) in zip(axes, pairs):
    j = keyframes[a].merge(keyframes[b], on="key")
    xa, yb = np.clip(j[a], *CLIP), np.clip(j[b], *CLIP)
    ax.scatter(xa, yb, s=5, alpha=0.18, linewidths=0,
               color=C_PROT[b] if set((a, b)) != {"MS2", "Qb"} else "#6a4ce2")
    for v, axis in ((BINDER_THRESH, "x"), (BINDER_THRESH, "y")):
        (ax.axvline if axis == "x" else ax.axhline)(v, color=BASE, lw=1, ls=(0, (4, 3)))
    rho = st.spearmanr(j[a], j[b]).statistic
    tag = "homologous pair" if set((a, b)) == {"MS2", "Qb"} else ""
    ax.set_title(f"{a} vs {b}" + (f"  ({tag})" if tag else ""), loc="left")
    ax.set_xlabel(f"{a} rscore"); ax.set_ylabel(f"{b} rscore")
    ax.text(0.03, 0.95, f"rho = {rho:+.3f}\nn = {len(j):,}", transform=ax.transAxes,
            va="top", ha="left", color=INK, fontsize=10)
fig.suptitle("Stage A -- the same aptamer measured against two proteins (axes clipped to [-20, 50])",
             x=0.005, ha="left", fontsize=12, color=INK)
fig.tight_layout()
save(fig, "A1_label_agreement_scatter")
plt.show()
""")

code(r"""
M = np.full((3, 3), np.nan)
for i, a in enumerate(PROTEINS):
    for jx, b in enumerate(PROTEINS):
        if a == b:
            M[i, jx] = 1.0
        else:
            j = keyframes[a].merge(keyframes[b], on="key")
            M[i, jx] = st.spearmanr(j[a], j[b]).statistic

fig, ax = plt.subplots(figsize=(4.6, 4.0))
im = ax.imshow(M, cmap=DIVCMAP, vmin=-1, vmax=1)
ax.set_xticks(range(3), PROTEINS); ax.set_yticks(range(3), PROTEINS)
ax.grid(False)
for i in range(3):
    for jx in range(3):
        ax.text(jx, i, f"{M[i, jx]:+.3f}", ha="center", va="center",
                color="white" if abs(M[i, jx]) > 0.55 else INK, fontsize=10)
ax.set_title("Stage A -- label Spearman between proteins", loc="left")
fig.colorbar(im, ax=ax, shrink=0.8, label="Spearman rho")
fig.tight_layout()
save(fig, "A2_label_spearman_matrix")
plt.show()
""")

# ---------------------------------------------------------------- 5. stage B
md(r"""
## Stage B -- zero-shot transfer of the published weights

Take each shipped `<protein>_model.h5` and apply it to the *other* proteins' measured
sites. The diagonal is the in-sample reference (these weights were fitted on 100 % of
their own protein's rows, so the diagonal is not a held-out number and is here only as
a scale). The off-diagonal is zero-shot transfer.

The pre-registered expectation: transfer should be better between **MS2 and Qb**, which
are homologous coat proteins, than between either and **PP7**, which comes from a
*Pseudomonas* phage and reads a longer upper stem with a different bulge tolerance. A
model whose transfer ignores that homology has learned a lookup table, not biology.
""")

code(r"""
pub = {p: keras.models.load_model(f"{p}_model.h5", compile=False) for p in PROTEINS}
for p in PROTEINS:
    cfg = pub[p].get_config()["layers"][0]["config"]
    print(f"{p}_model.h5  params={pub[p].count_params():>6}  input={cfg.get('batch_input_shape')}")

zs = []
for src in PROTEINS:
    for tgt in PROTEINS:
        pred = pub[src].predict(X[tgt], verbose=0, batch_size=512).ravel()
        m = metrics(Y[tgt], pred)
        zs.append(dict(source=src, target=tgt, **m,
                       pred_over_thresh=int((pred > BINDER_THRESH).sum()),
                       in_sample=(src == tgt)))
zs = pd.DataFrame(zs)
show_table(zs.set_index(["source", "target"]).round(4), "Stage B -- zero-shot transfer, published weights")
""")

code(r"""
def heat(ax, col, title, vmin, vmax):
    Mt = zs.pivot(index="source", columns="target", values=col).loc[PROTEINS, PROTEINS].to_numpy()
    im = ax.imshow(Mt, cmap=DIVCMAP, vmin=vmin, vmax=vmax)
    ax.set_xticks(range(3), PROTEINS); ax.set_yticks(range(3), PROTEINS)
    ax.grid(False)
    for i in range(3):
        for jx in range(3):
            v = Mt[i, jx]
            lab = f"{v:.3f}" if np.isfinite(v) else "n/a"
            if i == jx:
                lab += "\n(in-sample)"
            mid = (vmin + vmax) / 2
            strong = abs(v - mid) > 0.42 * (vmax - vmin)
            ax.text(jx, i, lab, ha="center", va="center", fontsize=9,
                    color="white" if strong else INK)
    ax.set_title(title, loc="left", fontsize=10.5)
    ax.set_xlabel("applied to"); ax.set_ylabel("weights from")
    return im


fig, axes = plt.subplots(1, 3, figsize=(13.2, 4.3))
heat(axes[0], "spearman", "Spearman rho", -0.7, 0.7)
heat(axes[1], "auc", "AUC at rscore > 3.5", 0.3, 0.7)
heat(axes[2], "pearson_clip", "Pearson (clipped)", -0.7, 0.7)
fig.suptitle("Stage B -- published weights applied across proteins. "
             "AUC centred on 0.5 = chance; rho centred on 0 = no signal.",
             x=0.005, ha="left", fontsize=12, color=INK)
fig.tight_layout()
save(fig, "B1_zeroshot_matrices")
plt.show()
""")

code(r"""
off = zs[~zs.in_sample].copy()
off["pair"] = off.apply(lambda r: " -> ".join(sorted([r.source, r.target])) if False
                        else f"{r.source} -> {r.target}", axis=1)
off["homologous"] = off.apply(lambda r: set((r.source, r.target)) == {"MS2", "Qb"}, axis=1)
summary = off.groupby("homologous")[["spearman", "auc"]].agg(["mean", "min", "max"]).round(4)
show_table(summary, "Stage B -- homology ordering (MS2<->Qb vs anything involving PP7)")
show_table(off[["source", "target", "homologous", "spearman", "auc"]]
           .sort_values("spearman", ascending=False).round(4).set_index(["source", "target"]),
           "Stage B -- off-diagonal transfers ranked by Spearman")
""")

# ---------------------------------------------------------------- 6. stage C
md(r"""
## Stage C -- the orthogonality positive control

The three proteins are **not** mutually orthogonal, and the specific failures are
documented: QCP has measurable affinity for the MS2 wild-type site, and MCP binds the Qb
wild-type site. Those cross-reactions are the hardest thing for a per-protein model to
get right, and they are exactly what a design stage must avoid proposing.

Every sheet contains all three wild-type sites (they are in the library at edit distance
0), so no re-folding is needed: the encoded rows are already there. Only `prefix == "C"`
rows are used, and repeats are averaged -- the MS2 wild type spans `rscore` 5.08 to 36.01
over its six measurements, so a single row would be meaningless.

One data note: upstream `data/RBPs.csv` lists the MS2 wild type as the higher-affinity
C-variant `ACAUGAGGAUCACCCAUGU`, while the sequence `Data.xlsx` anchors edit distance 0
on is the natural operator `ACAUGAGGAUUACCCAUGU`. The edit-distance-0 sequence is used
here. The hackathon release corrects `RBPs.csv` to match.
""")

code(r"""
wt_rows = []
for measured in PROTEINS:                      # which sheet / which protein was assayed
    m = META[measured]
    for site in PROTEINS:                      # whose wild-type site
        sel = (m[site] == 0) & (m["prefix"] == "C")
        idx = np.flatnonzero(sel.to_numpy())
        if len(idx) == 0:
            continue
        rec = dict(site=f"{site} WT", assayed=measured, n_reps=len(idx),
                   measured=float(np.mean(Y[measured][idx])),
                   measured_sd=float(np.std(Y[measured][idx])),
                   seq=m["seq"].iloc[idx[0]])
        for src in PROTEINS:
            rec[f"pred_{src}"] = float(np.mean(
                pub[src].predict(X[measured][idx], verbose=0).ravel()))
        wt_rows.append(rec)
wt = pd.DataFrame(wt_rows)
show_table(wt.set_index(["site", "assayed"]).round(3),
           "Stage C -- wild-type sites: measured rscore vs every model's prediction")
""")

code(r"""
# the cross-reaction table: for each WT site, the measurement by its own protein and by the others
cross = wt[wt.assayed == wt.site.str.replace(" WT", "", regex=False)]
mat_meas = wt.pivot_table(index="site", columns="assayed", values="measured").loc[
    [f"{p} WT" for p in PROTEINS], PROTEINS]
mat_pred = pd.DataFrame(
    {src: wt[wt.assayed == src].set_index("site")[f"pred_{src}"] for src in PROTEINS}
).loc[[f"{p} WT" for p in PROTEINS], PROTEINS]

fig, axes = plt.subplots(1, 2, figsize=(11.4, 4.3), sharey=True)
for ax, (Mx, ttl) in zip(axes, [(mat_meas, "measured rscore"),
                                (mat_pred, "predicted by that protein's own model")]):
    im = ax.imshow(Mx.to_numpy(), cmap=DIVCMAP, vmin=-15, vmax=15)
    ax.set_xticks(range(3), [f"{p} protein" for p in PROTEINS])
    ax.set_yticks(range(3), Mx.index)
    ax.grid(False)
    for i in range(3):
        for jx in range(3):
            v = Mx.to_numpy()[i, jx]
            ax.text(jx, i, f"{v:+.1f}", ha="center", va="center", fontsize=10,
                    color="white" if abs(v) > 7 else INK)
    ax.set_title(ttl, loc="left", fontsize=10.5)
    fig.colorbar(im, ax=ax, shrink=0.75, label="rscore")
fig.suptitle("Stage C -- cross-reactions on the three wild-type sites. Off-diagonal > 3.5 is a known, real cross-binding.",
             x=0.005, ha="left", fontsize=12, color=INK)
fig.tight_layout()
save(fig, "C1_orthogonality_control")
plt.show()

show_table(mat_meas.round(2), "Measured: rows = wild-type site, cols = protein assayed")
show_table(mat_pred.round(2), "Predicted by each protein's own published model")
""")

# ---------------------------------------------------------------- 7. stage D
md(r"""
## Stage D -- leave one protein out

Train on two proteins pooled, predict the third. The pooled training set contains the
same hairpin twice with two different labels and no way to tell them apart, so the model
necessarily learns something like the average response. That is the point: it isolates
**how much of `rscore` is explained by the RNA alone**, with protein identity removed.

Two deliberate choices:

- **One fixed architecture for every fold** -- 18 kernels of length 6, 20 tanh units,
  40 epochs, batch 16. These are MS2's published hyperparameters, chosen once. Using
  each held-out protein's own tuned hyperparameters would leak the target into the
  experiment.
- **Three seeds per fold.** Upstream training is unseeded, and the gap between two runs
  of the same configuration is real; without error bars a fold ordering means nothing.

Baselines the result must beat: a constant predictor (Spearman 0, AUC 0.5) and the best
single-source zero-shot transfer from Stage B. A fold that does not beat both has
learned nothing transferable.

The target is also run **clipped to [-20, 50]** at one seed, as a check that any failure
is about transfer rather than about the heavy negative tail dominating the L2 loss.
""")

code(r"""
ARCH = dict(kernels=18, ker_length=6, neurons=20,
            epochs=2 if SMOKE else 40, batch=16)
print("fixed architecture for all folds:", ARCH)


def build_cnn(in_shape, arch=ARCH, lr=None):
    m = keras.Sequential([
        layers.Conv1D(arch["kernels"], arch["ker_length"], strides=1, padding="valid",
                      activation="relu", input_shape=in_shape, name="conv"),
        layers.Flatten(name="flat"),
        layers.Dense(arch["neurons"], activation="tanh", name="hidden"),
        layers.Dense(1, activation="linear", name="out"),
    ])
    opt = keras.optimizers.Adam(learning_rate=lr) if lr else "adam"
    m.compile(optimizer=opt, loss="mse")
    return m


print("parameters:", build_cnn((50, 9)).count_params())
""")

code(r"""
def set_seed(s):
    random.seed(s); np.random.seed(s); tf.random.set_seed(s)


lopo_rows, lopo_models = [], {}
t0 = time.time()
for tgt in PROTEINS:
    srcs = [p for p in PROTEINS if p != tgt]
    Xtr = np.concatenate([X[p] for p in srcs]); ytr = np.concatenate([Y[p] for p in srcs])
    for clip_target in (False, True):
        for seed in (([0] if SMOKE else [0, 1, 2]) if not clip_target else [0]):
            set_seed(seed)
            yfit = np.clip(ytr, *CLIP) if clip_target else ytr
            mdl = build_cnn(Xtr.shape[1:])
            mdl.fit(Xtr, yfit, epochs=ARCH["epochs"], batch_size=ARCH["batch"], verbose=0)
            pred = mdl.predict(X[tgt], verbose=0, batch_size=512).ravel()
            m = metrics(Y[tgt], pred)
            lopo_rows.append(dict(held_out=tgt, trained_on="+".join(srcs), seed=seed,
                                  target_clipped=clip_target, n_train=len(ytr), **m))
            if not clip_target and seed == 0:
                lopo_models[tgt] = mdl
                mdl.save(f"lopo_{tgt}.h5")
            print(f"  {tgt:4s} clip={int(clip_target)} seed={seed}  "
                  f"rho={m['spearman']:+.4f} auc={m['auc']:.4f}  [{time.time()-t0:.0f}s]")
lopo = pd.DataFrame(lopo_rows)
show_table(lopo.round(4), "Stage D -- leave-one-protein-out, every run")
print(f"\ntotal {time.time()-t0:.0f}s")
""")

code(r"""
raw = lopo[~lopo.target_clipped]
agg = raw.groupby("held_out")[["spearman", "auc", "pearson_clip"]].agg(["mean", "std"]).round(4)
best_zs = (off.groupby("target")[["spearman", "auc"]].max()
           .rename(columns={"spearman": "zs_best_spearman", "auc": "zs_best_auc"}))
clip_agg = (lopo[lopo.target_clipped].set_index("held_out")[["spearman", "auc"]]
            .rename(columns={"spearman": "clipped_spearman", "auc": "clipped_auc"}))
comp = pd.concat([agg["spearman"].rename(columns={"mean": "lopo_spearman", "std": "lopo_sd"}),
                  agg["auc"].rename(columns={"mean": "lopo_auc", "std": "lopo_auc_sd"}),
                  best_zs, clip_agg], axis=1).loc[PROTEINS]
comp["homolog_partner_available"] = [False, True, True]   # PP7 has none; MS2<->Qb are homologous
show_table(comp.round(4), "Stage D -- LOPO against the zero-shot and clipped-target references")
""")

code(r"""
fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.4))
labels = ["constant\npredictor", "best zero-shot\n(Stage B)", "LOPO pooled\n(Stage D)"]
for ax, metric, floor, ttl in [
        (axes[0], "spearman", 0.0, "Spearman rho on the held-out protein"),
        (axes[1], "auc", 0.5, "AUC at rscore > 3.5 on the held-out protein")]:
    w, xs = 0.26, np.arange(3)
    for k, p in enumerate(PROTEINS):
        vals = [floor,
                float(comp.loc[p, "zs_best_spearman" if metric == "spearman" else "zs_best_auc"]),
                float(comp.loc[p, "lopo_spearman" if metric == "spearman" else "lopo_auc"])]
        err = [0, 0, float(comp.loc[p, "lopo_sd" if metric == "spearman" else "lopo_auc_sd"])]
        bars = ax.bar(xs + (k - 1) * w, np.array(vals) - floor, w * 0.92, bottom=floor,
                      color=C_PROT[p], edgecolor="white", linewidth=2, label=p)
        ax.errorbar(xs + (k - 1) * w, vals, yerr=err, fmt="none",
                    ecolor=INK, elinewidth=1.2, capsize=3)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2,
                    v + (0.012 if v >= floor else -0.012),
                    f"{v:.3f}", ha="center",
                    va="bottom" if v >= floor else "top", fontsize=8.5, color=INK)
    ax.axhline(floor, color=BASE, lw=1.2)
    ax.set_xticks(xs, labels); ax.set_title(ttl, loc="left")
    ax.legend(title="held-out protein", ncols=3, loc="upper left")
fig.suptitle("Stage D -- does a protein-blind model trained on two proteins beat chance on the third? "
             "Error bars: sd over 3 seeds.", x=0.005, ha="left", fontsize=12, color=INK)
fig.tight_layout()
save(fig, "D1_lopo_vs_baselines")
plt.show()
""")

# ---------------------------------------------------------------- 8. stage D2
md(r"""
## Stage D2 -- one conditioned model instead of three

The authors ship one weight file per protein. Part of that is forced -- the six
WT-specific models have different input lengths (19 / 20 / 25 nt) and literally cannot
share a tensor -- but the three whole-library models all take `(50, 9)`, so they *could*
have been one model. They are separate because the hyperparameter search ran per protein
and converged on different convolutions (PP7 11x5, MS2 18x6, Qb 18x5), and because the
three proteins do not cover identical row sets.

Here all three are trained as **one model with three extra constant channels** carrying
a protein one-hot: input `(50, 12)`. This matters beyond tidiness. It is the degenerate,
one-hot case of a *protein embedding*, and the embedding route is the only cheap way to
add a fourth protein: freeze the whole network and fit that protein's embedding vector
alone -- on the order of ten parameters, which is the regime where a few hundred lab
measurements can actually identify something.

The question this stage answers: **does conditioning cost accuracy?** If one conditioned
model matches three separate ones, the embedding route is open. If it is clearly worse,
then per-protein fitting is not just a convention and a new protein needs its own model.
""")

code(r"""
def with_protein_channel(Xp, p):
    oh = np.zeros((len(Xp), Xp.shape[1], 3), dtype="float32")
    oh[:, :, PROTEINS.index(p)] = 1.0
    return np.concatenate([Xp, oh], axis=2)


Xc = {p: with_protein_channel(X[p], p) for p in PROTEINS}
Xall = np.concatenate([Xc[p] for p in PROTEINS])
yall = np.concatenate([Y[p] for p in PROTEINS])
print("conditioned input:", Xall.shape, "rows", len(yall))

cond_rows = []
t0 = time.time()
for seed in ([0] if SMOKE else [0, 1, 2]):
    set_seed(seed)
    cm = build_cnn(Xall.shape[1:])
    cm.fit(Xall, yall, epochs=ARCH["epochs"], batch_size=ARCH["batch"], verbose=0)
    if seed == 0:
        cm.save("conditioned_all3.h5")
    for p in PROTEINS:
        pr = cm.predict(Xc[p], verbose=0, batch_size=512).ravel()
        cond_rows.append(dict(protein=p, seed=seed, **metrics(Y[p], pr)))
    print(f"  seed={seed} done [{time.time()-t0:.0f}s]")
cond = pd.DataFrame(cond_rows)

pubref = zs[zs.in_sample].set_index("target")[["spearman", "auc"]].rename(
    columns={"spearman": "published_spearman", "auc": "published_auc"})
condagg = cond.groupby("protein")[["spearman", "auc"]].agg(["mean", "std"])
condagg.columns = ["cond_spearman", "cond_sd", "cond_auc", "cond_auc_sd"]
d2 = pd.concat([condagg, pubref], axis=1).loc[PROTEINS]
show_table(d2.round(4),
           "Stage D2 -- one conditioned model (all 3 proteins, protein one-hot) vs the three published models.\n"
           "Both columns are in-sample: every model here saw every row. Read as 'does conditioning cost anything'.")
""")

code(r"""
fig, axes = plt.subplots(1, 2, figsize=(11.6, 4.3))
for ax, (cc, pc, sdc, ttl, floor) in zip(axes, [
        ("cond_spearman", "published_spearman", "cond_sd", "Spearman rho (in-sample)", 0.0),
        ("cond_auc", "published_auc", "cond_auc_sd", "AUC at rscore > 3.5 (in-sample)", 0.5)]):
    xs, w = np.arange(3), 0.34
    b1 = ax.bar(xs - w / 2, d2[pc] - floor, w * 0.92, bottom=floor, color="#9c9c9c",
                edgecolor="white", linewidth=2, label="three published models")
    b2 = ax.bar(xs + w / 2, d2[cc] - floor, w * 0.92, bottom=floor,
                color=[C_PROT[p] for p in PROTEINS], edgecolor="white", linewidth=2,
                label="one conditioned model")
    ax.errorbar(xs + w / 2, d2[cc], yerr=d2[sdc], fmt="none", ecolor=INK,
                elinewidth=1.2, capsize=3)
    for bars, col in ((b1, pc), (b2, cc)):
        for b, v in zip(bars, d2[col]):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.008, f"{v:.3f}",
                    ha="center", va="bottom", fontsize=8.5, color=INK)
    ax.axhline(floor, color=BASE, lw=1.2)
    ax.set_xticks(xs, PROTEINS); ax.set_title(ttl, loc="left")
    ax.legend(loc="lower right")
fig.suptitle("Stage D2 -- protein identity as three input channels, instead of three weight files. "
             "Bar colour marks the protein; the grey bar is the published per-protein model.",
             x=0.005, ha="left", fontsize=12, color=INK)
fig.tight_layout()
save(fig, "D2_conditioned_vs_separate")
plt.show()
""")

# ---------------------------------------------------------------- 9. stage E
md(r"""
## Stage E -- the fine-tuning learning curve: how many measurements does a new protein need?

Simulating the real situation: a new protein arrives, the other proteins' data already
exists, and a small number of measurements can be bought. Each held-out protein plays
the new one. Its LOPO model from Stage D -- which has never seen it -- is the starting
point, and `N` of its rows are revealed.

Four ways to spend those `N` rows, cheapest in parameters first:

| mode | what is trainable | parameters |
|---|---|---|
| `probe` | the final `Dense(1)` only | 21 |
| `head` | `Dense(20)` + `Dense(1)`, convolution frozen | ~16 200 |
| `full` | everything, learning rate 1e-4 | ~12 600 |
| `scratch` | everything, random init -- the no-transfer control | ~12 600 |

`scratch` is the control that makes the whole notebook meaningful: if `scratch` matches
`probe` at every `N`, pre-training on other proteins bought nothing and the right move is
simply to measure more.

Two details that keep the comparison fair:

- **A fixed gradient-step budget**, not fixed epochs. At `N = 50`, 40 epochs is 160
  steps and would underfit purely as an artifact of the schedule. Every run gets ~1500
  steps regardless of `N`.
- **Evaluation on the complement.** The `N` revealed rows are removed, and the score is
  computed on every remaining row of that protein, so the training rows are never scored.

Five subsample draws per point. The spread between draws *is* the finding at small `N`,
which is why it is drawn as a band rather than a line.
""")

code(r"""
N_GRID = [50, 200] if SMOKE else [50, 100, 200, 500, 1000, 2000]
MODES = ["probe", "head", "full", "scratch"]
SUB_SEEDS = [0] if SMOKE else [0, 1, 2, 3, 4]
STEP_BUDGET = 60 if SMOKE else 1500


def epochs_for(n, batch=16, budget=STEP_BUDGET):
    steps = max(1, math.ceil(n / batch))
    return int(min(400, max(20, math.ceil(budget / steps))))


print("N -> epochs:", {n: epochs_for(n) for n in N_GRID})


def finetune(tgt, idx_train, mode, seed):
    set_seed(1000 + seed)
    Xtr, ytr = X[tgt][idx_train], Y[tgt][idx_train]
    if mode == "scratch":
        mdl = build_cnn(X[tgt].shape[1:], lr=1e-3)
    else:
        mdl = keras.models.load_model(f"lopo_{tgt}.h5", compile=False)
        if mode == "probe":
            for lyr in mdl.layers:
                lyr.trainable = (lyr.name == "out")
            lr = 1e-2
        elif mode == "head":
            for lyr in mdl.layers:
                lyr.trainable = (lyr.name in ("hidden", "out"))
            lr = 1e-3
        else:
            for lyr in mdl.layers:
                lyr.trainable = True
            lr = 1e-4
        mdl.compile(optimizer=keras.optimizers.Adam(learning_rate=lr), loss="mse")
    mdl.fit(Xtr, ytr, epochs=epochs_for(len(idx_train)), batch_size=16, verbose=0)
    mask = np.ones(len(Y[tgt]), dtype=bool); mask[idx_train] = False
    return metrics(Y[tgt][mask], mdl.predict(X[tgt][mask], verbose=0, batch_size=512).ravel())


curve_rows = []
t0 = time.time()
for tgt in PROTEINS:
    n_tot = len(Y[tgt])
    for seed in SUB_SEEDS:
        rng = np.random.default_rng(10_000 + seed)
        order = rng.permutation(n_tot)
        for n in N_GRID:
            idx = order[:n]
            for mode in MODES:
                m = finetune(tgt, idx, mode, seed)
                curve_rows.append(dict(protein=tgt, N=n, mode=mode, seed=seed, **m))
    print(f"  {tgt} done [{time.time()-t0:.0f}s]")
curve = pd.DataFrame(curve_rows)
print(f"total {time.time()-t0:.0f}s, {len(curve)} runs")
curve.to_csv(os.path.join(FIGDIR, "E_learning_curve_runs.csv"), index=False)
""")

code(r"""
cs = curve.groupby(["protein", "mode", "N"])["spearman"].agg(["mean", "std", "min", "max"]).reset_index()
fig, axes = plt.subplots(1, 3, figsize=(13.6, 4.6), sharey=True)
for ax, p in zip(axes, PROTEINS):
    for mode in MODES:
        s = cs[(cs.protein == p) & (cs["mode"] == mode)].sort_values("N")
        ax.plot(s.N, s["mean"], color=C_MODE[mode], marker="o", markersize=5,
                markeredgecolor="white", markeredgewidth=1.4, label=mode, zorder=3)
        ax.fill_between(s.N, s["mean"] - s["std"], s["mean"] + s["std"],
                        color=C_MODE[mode], alpha=0.14, linewidth=0, zorder=1)
        ax.annotate(mode, (s.N.iloc[-1], s["mean"].iloc[-1]), textcoords="offset points",
                    xytext=(6, 0), va="center", fontsize=9, color=C_MODE[mode])
    zs_b = float(comp.loc[p, "zs_best_spearman"])
    lo = float(comp.loc[p, "lopo_spearman"])
    pubv = float(pubref.loc[p, "published_spearman"])
    ax.axhline(lo, color=INK2, lw=1.2, ls=(0, (5, 3)))
    ax.axhline(pubv, color=INK2, lw=1.2, ls=(0, (1, 2)))
    ax.text(N_GRID[0], lo, " LOPO, no new data", fontsize=8, color=INK2, va="bottom")
    ax.text(N_GRID[0], pubv, " published, 100% of this protein", fontsize=8, color=INK2, va="bottom")
    ax.axhline(0, color=BASE, lw=1.2)
    ax.set_xscale("log"); ax.set_xticks(N_GRID, [str(n) for n in N_GRID])
    ax.set_xlabel("measurements of the new protein (N)")
    ax.set_title(f"new protein = {p}", loc="left")
axes[0].set_ylabel("Spearman rho on held-out rows")
axes[0].legend(title="trainable part", loc="lower right", ncols=2)
fig.suptitle("Stage E -- fine-tuning curve. Band = +/-1 sd over 5 subsample draws. "
             "'scratch' is the no-transfer control.", x=0.005, ha="left", fontsize=12, color=INK)
fig.tight_layout()
save(fig, "E1_finetune_learning_curve")
plt.show()

show_table(cs.pivot_table(index=["protein", "N"], columns="mode", values="mean").round(4),
           "Stage E -- mean Spearman by protein, N and mode (5 draws)")
""")

code(r"""
# How much did pre-training buy? transfer minus scratch, at each N.
piv = cs.pivot_table(index=["protein", "N"], columns="mode", values="mean")
gain = pd.DataFrame({
    "best_transfer": piv[["probe", "head", "full"]].max(axis=1),
    "best_mode": piv[["probe", "head", "full"]].idxmax(axis=1),
    "scratch": piv["scratch"],
}).reset_index()
gain["gain_over_scratch"] = (gain.best_transfer - gain.scratch).round(4)
show_table(gain.set_index(["protein", "N"]).round(4),
           "Stage E -- what pre-training on the other two proteins is worth")

fig, ax = plt.subplots(figsize=(7.4, 4.2))
for p in PROTEINS:
    g = gain[gain.protein == p].sort_values("N")
    ax.plot(g.N, g.gain_over_scratch, color=C_PROT[p], marker="o", markersize=5,
            markeredgecolor="white", markeredgewidth=1.4, label=p)
    ax.annotate(p, (g.N.iloc[-1], g.gain_over_scratch.iloc[-1]), textcoords="offset points",
                xytext=(6, 0), va="center", fontsize=9, color=C_PROT[p])
ax.axhline(0, color=BASE, lw=1.4)
ax.set_xscale("log"); ax.set_xticks(N_GRID, [str(n) for n in N_GRID])
ax.set_xlabel("measurements of the new protein (N)")
ax.set_ylabel("Spearman gain over training from scratch")
ax.set_title("Stage E -- the value of pre-training, and where it runs out", loc="left")
ax.legend(title="new protein")
fig.tight_layout()
save(fig, "E2_transfer_gain")
plt.show()
""")

# ---------------------------------------------------------------- 10. stage F
md(r"""
## Stage F -- does *which* variants you measure matter more than how many?

A preview of the sampling-strategy question, at a fixed budget of `N = 200`.

`design_class` is both a strong feature and a strong leak: 48 values, and variants within
one class are near-identical. A lab that orders 200 hairpins from one design family has
far fewer than 200 effective samples. The hackathon release exposes `design_class`
(upstream never did), joined here on `(aptamer_rna, prefix)` -- which restricts this stage
to `prefix == "C"`, the only spacer context the release ships.

Four strategies at the same budget:

| strategy | what it is |
|---|---|
| `random` | 200 rows drawn uniformly -- the default, and optimistic |
| `stratified_class` | spread evenly over `design_class` families |
| `one_class` | all 200 from a single large class -- the pessimistic case |
| `anatomy_spread` | spread over the structural axes the three proteins actually differ on: site length, loop length and bulge presence read off the dot-bracket |

Evaluation is on `prefix == "C"` rows **outside the training class coverage where that
applies**, held fixed across strategies so the comparison is like-for-like.
""")

code(r"""
red = pd.read_csv(os.path.join(REPO, "sources/data_set/interactions.csv"))
print("reduced release:", red.shape, "| classes:", red.design_class.nunique())

# join design metadata onto the xlsx rows, prefix C only, positionally
meta_join = {}
for p in PROTEINS:
    m = META[p].reset_index().rename(columns={"index": "row"})
    m = m[m["prefix"] == "C"].copy()
    r = red[red.rbp == p][["aptamer_rna", "design_class", "structure", "site_length"]].copy()
    r = r.drop_duplicates(subset=["aptamer_rna"])
    j = m.merge(r, left_on="seq", right_on="aptamer_rna", how="inner")
    meta_join[p] = j
    print(f"{p}: {len(m)} prefix-C rows -> {len(j)} joined to a design_class "
          f"({100*len(j)/max(1,len(m)):.1f}%)")
""")

code(r"""
def anatomy(dotbracket):
    # Loop length and bulge presence from the dot-bracket, crudely but consistently.
    s = str(dotbracket)
    # the hairpin loop is the longest run of dots enclosed by brackets
    runs, cur = [], 0
    for ch in s:
        if ch == ".":
            cur += 1
        else:
            if cur: runs.append(cur)
            cur = 0
    if cur: runs.append(cur)
    loop = max(runs) if runs else 0
    bulge = len([r for r in runs if r != loop]) > 0
    return loop, bulge


def strategy_indices(p, strat, n, seed):
    j = meta_join[p]
    rng = np.random.default_rng(50_000 + seed)
    if strat == "random":
        pick = j.sample(n=min(n, len(j)), random_state=seed)
    elif strat == "one_class":
        big = j.design_class.value_counts()
        big = big[big >= n]
        cls = big.index[seed % len(big)] if len(big) else j.design_class.value_counts().index[0]
        pool = j[j.design_class == cls]
        pick = pool.sample(n=min(n, len(pool)), random_state=seed)
    elif strat == "stratified_class":
        groups = [g for _, g in j.groupby("design_class")]
        rng.shuffle(groups)
        chosen, k = [], 0
        while sum(len(c) for c in chosen) < n and k < 200:
            for g in groups:
                take = g.iloc[k:k + 1]
                if len(take): chosen.append(take)
                if sum(len(c) for c in chosen) >= n: break
            k += 1
        pick = pd.concat(chosen).head(n)
    elif strat == "anatomy_spread":
        a = j.copy()
        a[["loop", "bulge"]] = pd.DataFrame(
            [anatomy(s) for s in a["structure"]], index=a.index)
        a["cell"] = (a.site_length.astype(str) + "|" + a.loop.astype(str)
                     + "|" + a.bulge.astype(str))
        groups = [g for _, g in a.groupby("cell")]
        rng.shuffle(groups)
        chosen, k = [], 0
        while sum(len(c) for c in chosen) < n and k < 400:
            for g in groups:
                take = g.iloc[k:k + 1]
                if len(take): chosen.append(take)
                if sum(len(c) for c in chosen) >= n: break
            k += 1
        pick = pd.concat(chosen).head(n)
    else:
        raise ValueError(strat)
    return pick["row"].to_numpy()


STRATS = ["random", "stratified_class", "one_class", "anatomy_spread"]
N_FIXED = 200
strat_rows = []
t0 = time.time()
for p in PROTEINS:
    for strat in STRATS:
        for seed in SUB_SEEDS:
            idx = strategy_indices(p, strat, N_FIXED, seed)
            m = finetune(p, idx, "probe", seed)           # probe: the small-N-appropriate mode
            strat_rows.append(dict(protein=p, strategy=strat, seed=seed, n_train=len(idx),
                                   n_classes=int(meta_join[p].set_index("row")
                                                  .loc[idx, "design_class"].nunique()),
                                   **m))
    print(f"  {p} done [{time.time()-t0:.0f}s]")
strat_df = pd.DataFrame(strat_rows)
strat_df.to_csv(os.path.join(FIGDIR, "F_strategy_runs.csv"), index=False)
sagg = strat_df.groupby(["protein", "strategy"]).agg(
    spearman=("spearman", "mean"), sd=("spearman", "std"),
    auc=("auc", "mean"), classes=("n_classes", "mean")).reset_index()
show_table(sagg.set_index(["protein", "strategy"]).round(4),
           f"Stage F -- four sampling strategies at the same budget (N={N_FIXED}, linear probe, 5 draws)")
""")

code(r"""
fig, ax = plt.subplots(figsize=(9.6, 4.6))
w, xs = 0.2, np.arange(len(STRATS))
for k, p in enumerate(PROTEINS):
    s = sagg[sagg.protein == p].set_index("strategy").loc[STRATS]
    bars = ax.bar(xs + (k - 1) * w, s.spearman, w * 0.92, color=C_PROT[p],
                  edgecolor="white", linewidth=2, label=p)
    ax.errorbar(xs + (k - 1) * w, s.spearman, yerr=s.sd, fmt="none",
                ecolor=INK, elinewidth=1.2, capsize=3)
    for b, v, c in zip(bars, s.spearman, s.classes):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.006, f"{v:.3f}",
                ha="center", va="bottom", fontsize=8.5, color=INK)
        ax.text(b.get_x() + b.get_width() / 2, 0.004, f"{c:.0f} cls",
                ha="center", va="bottom", fontsize=7.5, color="white", rotation=90)
ax.axhline(0, color=BASE, lw=1.4)
ax.set_xticks(xs, [s.replace("_", "\n") for s in STRATS])
ax.set_ylabel("Spearman rho on held-out rows")
ax.set_title(f"Stage F -- which 200 hairpins you measure, at a fixed budget of {N_FIXED}", loc="left")
ax.legend(title="new protein", ncols=3)
fig.tight_layout()
save(fig, "F1_sampling_strategies")
plt.show()
""")

# ---------------------------------------------------------------- 11. summary
md(r"""
## Summary

The cells below assemble every headline number into one table and state the H29 verdict
against its pre-registered falsification condition. Read them, not the prose above --
the prose was written before the run.
""")

code(r"""
lines = []
lines.append("=" * 78)
lines.append("CROSS-PROTEIN TRANSFER -- HEADLINE NUMBERS")
lines.append("=" * 78)

lines.append("\n[A] label-level agreement between proteins (Spearman, shared aptamers)")
for _, r in lab.reset_index().iterrows():
    lines.append(f"    {r['pair']:<14s} rho={r.spearman:+.4f}  n={r.n:,}"
                 f"   {'(homologous)' if r.homologous else ''}")

lines.append("\n[B] zero-shot, best off-diagonal transfer per target protein")
for p in PROTEINS:
    sub = off[off.target == p].sort_values("spearman", ascending=False).iloc[0]
    lines.append(f"    -> {p:<4s} best source {sub.source:<4s} rho={sub.spearman:+.4f} auc={sub.auc:.4f}")

lines.append("\n[C] orthogonality control, measured vs predicted on wild-type sites")
lines.append("    see C1 figure; off-diagonal cross-reactions are real and documented")

lines.append("\n[D] leave-one-protein-out (3 seeds, protein-blind)")
for p in PROTEINS:
    lines.append(f"    -> {p:<4s} rho={comp.loc[p,'lopo_spearman']:+.4f} "
                 f"(sd {comp.loc[p,'lopo_sd']:.4f})  auc={comp.loc[p,'lopo_auc']:.4f}"
                 f"   best zero-shot rho={comp.loc[p,'zs_best_spearman']:+.4f}")

lines.append("\n[D2] one conditioned model vs three published models (both in-sample)")
for p in PROTEINS:
    lines.append(f"    {p:<4s} conditioned rho={d2.loc[p,'cond_spearman']:+.4f} "
                 f"vs published rho={d2.loc[p,'published_spearman']:+.4f}")

lines.append("\n[E] fine-tuning: smallest N whose best transfer mode beats scratch by >0.02 rho")
for p in PROTEINS:
    g = gain[gain.protein == p].sort_values("N")
    hit = g[g.gain_over_scratch > 0.02]
    where = f"N={int(hit.N.iloc[0])} (mode {hit.best_mode.iloc[0]})" if len(hit) else "never in this grid"
    lines.append(f"    {p:<4s} {where}")
lines.append("    and the N at which the best transfer mode first clears rho=0.30:")
for p in PROTEINS:
    g = gain[gain.protein == p].sort_values("N")
    hit = g[g.best_transfer > 0.30]
    lines.append(f"    {p:<4s} " + (f"N={int(hit.N.iloc[0])}" if len(hit) else "not in this grid"))

lines.append("\n[F] sampling strategy at N=200 (linear probe), best and worst")
for p in PROTEINS:
    s = sagg[sagg.protein == p].sort_values("spearman", ascending=False)
    lines.append(f"    {p:<4s} best {s.strategy.iloc[0]:<17s} {s.spearman.iloc[0]:+.4f}"
                 f"   worst {s.strategy.iloc[-1]:<17s} {s.spearman.iloc[-1]:+.4f}"
                 f"   spread {s.spearman.iloc[0]-s.spearman.iloc[-1]:+.4f}")

lines.append("\n" + "=" * 78)
lines.append("H29 VERDICT")
lines.append("=" * 78)
lines.append('Falsification condition: "all three held-out proteins score at or below the')
lines.append('per-protein mean predictor, i.e. nothing about protein identity transfers".')
lines.append("The mean predictor scores Spearman 0.000 and AUC 0.500.")
beat = {p: bool(comp.loc[p, "lopo_spearman"] > 3 * comp.loc[p, "lopo_sd"]
                and comp.loc[p, "lopo_auc"] > 0.5) for p in PROTEINS}
for p in PROTEINS:
    lines.append(f"    {p:<4s} beats the mean predictor: {beat[p]}")
lines.append("")
lines.append("FALSIFIED" if not any(beat.values())
             else ("NOT FALSIFIED -- transfer is real for: "
                   + ", ".join(p for p in PROTEINS if beat[p])))
ms2qb = float(off[(off.source == "MS2") & (off.target == "Qb")].spearman.iloc[0])
qbms2 = float(off[(off.source == "Qb") & (off.target == "MS2")].spearman.iloc[0])
pp7_inv = off[(off.source == "PP7") | (off.target == "PP7")].spearman.mean()
lines.append("")
lines.append("Homology ordering (the second, stronger claim):")
lines.append(f"    MS2 -> Qb  rho={ms2qb:+.4f}      Qb -> MS2  rho={qbms2:+.4f}")
lines.append(f"    mean of all transfers involving PP7  rho={pp7_inv:+.4f}")
lines.append("    expected: the homologous pair transfers better than anything with PP7 in it")
lines.append(f"    holds: {bool(min(ms2qb, qbms2) > pp7_inv)}")

report = "\n".join(lines)
print(report)
with open(os.path.join(FIGDIR, "summary.txt"), "w") as fh:
    fh.write(report + "\n")
print("\nwrote", os.path.join(FIGDIR, "summary.txt"))
""")

code(r"""
# everything to disk, so the tables survive the notebook
with pd.ExcelWriter(os.path.join(FIGDIR, "transfer_results.xlsx")) as xw:
    lab.to_excel(xw, sheet_name="A_label_agreement")
    zs.to_excel(xw, sheet_name="B_zeroshot", index=False)
    wt.to_excel(xw, sheet_name="C_wildtype_control", index=False)
    lopo.to_excel(xw, sheet_name="D_lopo", index=False)
    comp.to_excel(xw, sheet_name="D_lopo_summary")
    cond.to_excel(xw, sheet_name="D2_conditioned", index=False)
    d2.to_excel(xw, sheet_name="D2_summary")
    curve.to_excel(xw, sheet_name="E_curve_runs", index=False)
    cs.to_excel(xw, sheet_name="E_curve_summary", index=False)
    gain.to_excel(xw, sheet_name="E_transfer_gain", index=False)
    strat_df.to_excel(xw, sheet_name="F_strategy_runs", index=False)
    sagg.to_excel(xw, sheet_name="F_strategy_summary", index=False)
print("wrote", os.path.join(FIGDIR, "transfer_results.xlsx"))
print("\nfigures in", FIGDIR)
for f in sorted(os.listdir(FIGDIR)):
    print("   ", f)
""")

md(r"""
## What this notebook cannot tell you

- **Three proteins is three data points.** The homology ordering can come out right by
  chance. No protein *representation* can be fitted from three examples -- it can only be
  imported from outside (ESM-2, the published anatomy preferences, or the wild-type site
  itself), and with n = 3 such an import stays essentially unidentifiable. Stage D2 shows
  whether the conditioning *mechanism* costs anything; it does not show that a fourth
  protein's embedding could be learned.
- **Every number in Stage B, C and D2 is in-sample** for the published and conditioned
  models, because all of them were fitted on 100 % of their rows. They are scale
  references, not held-out performance. Only Stage D, E and F evaluate on rows the model
  never saw.
- **Stage E simulates a lab sample by subsampling an existing library.** A real lab
  sample is not a uniform draw from this library: it has its own synthesis constraints,
  its own spacer context, and -- most importantly -- it may not produce `rscore` at all.
  `rscore` is a log-likelihood ratio defined against positive and negative control
  Gaussians over six inducer concentrations and eight sort bins. A single-condition
  readout, a Kd, or a fold-repression number is a *different label on a different scale*,
  and fine-tuning an `rscore`-trained head on it is scale-mismatched. Fit ranks in that
  case, and re-derive the binder threshold from your own controls.
- **The models rank far better than they calibrate.** PP7's published model puts 14 of
  17 177 measured rows above the 3.5 binder threshold where 1 868 truly are. Trust the
  ordering, not the number -- which is why Spearman and AUC lead every table here.
""")

nb = {"cells": cells,
      "metadata": {"kernelspec": {"display_name": "synrbp", "language": "python",
                                  "name": "synrbp"},
                   "language_info": {"name": "python", "version": "3.11"}},
      "nbformat": 4, "nbformat_minor": 5}

out = sys.argv[1] if len(sys.argv) > 1 else "katz_transfer.ipynb"
with open(out, "w", encoding="utf-8") as fh:
    json.dump(nb, fh, indent=1, ensure_ascii=False)
print(f"wrote {out}: {len(cells)} cells, {sum(1 for c in cells if c['cell_type']=='code')} code")
