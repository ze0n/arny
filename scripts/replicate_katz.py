"""Reproduce the Katz et al. 2021 models on the distributed dataset, then re-score them honestly.

This is the published baseline every later number is quoted against. It runs the paper's own
protocol first -- per protein, random 80/20, their final hyper-parameters -- so our numbers are
directly comparable to theirs, and then the same models on splits that do not leak.

    python scripts/replicate_katz.py                          # paper protocol, both models
    python scripts/replicate_katz.py --axis all --seeds 0,1,2  # add the honest axes
    python scripts/replicate_katz.py --model wl --axis unseen_design

Axes:
    random               the paper's split. Near-identical design-family members span the fold,
                         so this is the flattering number and is reported as a leak reference.
    unseen_site          whole aptamer_ids held out. DEGENERATE for the two per-protein models:
                         inside one protein's rows each aptamer_id occurs exactly once, so
                         holding out sites IS a random row split, and it measured as one -- 0.409
                         to 0.424 Spearman against random's 0.394 to 0.410. The axis only carries
                         information for the cross-protein model, where one site appears up to
                         three times.
    unseen_design        whole design families held out: the strongest leak in the file, and the
                         axis that actually costs something. Named as in arny.splits.
    lopo_pp7 | lopo_ms2 | lopo_qb
                         one protein held out entirely. Needs --model cross or blind.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from arny import katz as K  # noqa: E402

DATA = ROOT / "sources" / "data_set" / "interactions.csv"
OUT = ROOT / "runs" / "katz"

PUBLISHED = {  # paper, held-out 20%, Pearson. WT-specific is the delta=C column of Fig 3b.
    "wt": {"range": (0.27, 0.59), "note": "Pearson 0.27-0.59 across proteins and both contexts"},
    "wl": {"range": (0.44, None), "note": "Pearson > 0.44 for each protein, AUC > 0.59"},
}
AXES = ("random", "unseen_site", "unseen_design")
#: axes only the cross-protein model can run: a per-protein model has nothing to hold out.
CROSS_AXES = ("random", "unseen_site", "unseen_design", "lopo_pp7", "lopo_ms2", "lopo_qb")
LOPO = {"lopo_pp7": "PP7", "lopo_ms2": "MS2", "lopo_qb": "Qb"}
RBPS = ROOT / "sources" / "data_set" / "RBPs.csv"


def load() -> pd.DataFrame:
    df = pd.read_csv(DATA)
    # one value per (site, protein): the 155 replicate rows are repeat measurements, so median
    # them rather than letting one pair contribute several rows to one side of a split.
    key = ["aptamer_id", "rbp"]
    agg = df.groupby(key, as_index=False).agg(
        rscore=("rscore", "median"),
        aptamer_rna=("aptamer_rna", "first"),
        structure=("structure", "first"),
        site_length=("site_length", "first"),
        design_class=("design_class", "first"),
        suffix=("suffix", "first"),
    )
    if len(agg) < len(df):
        print(f"  collapsed {len(df) - len(agg)} replicate rows by median")
    return agg


def make_split(sub: pd.DataFrame, axis: str, seed: int, test_frac: float = 0.2):
    """(train_idx, test_idx) as positional indices into `sub`."""
    rng = np.random.default_rng(seed)
    n = len(sub)
    if axis in LOPO:
        mask = (sub.rbp == LOPO[axis]).to_numpy()
        if not mask.any():
            raise ValueError(f"{axis}: no rows for {LOPO[axis]}")
        return np.flatnonzero(~mask), np.flatnonzero(mask)
    if axis == "random":
        idx = rng.permutation(n)
        cut = int(n * (1 - test_frac))
        return idx[:cut], idx[cut:]
    col = {"unseen_site": "aptamer_id", "unseen_design": "design_class"}[axis]
    groups = sub[col].to_numpy()
    uniq = rng.permutation(np.unique(groups))
    held, acc, target = set(), 0, test_frac * n
    for g in uniq:
        if acc >= target:
            break
        held.add(g)
        acc += int((groups == g).sum())
    mask = np.isin(groups, list(held))
    return np.flatnonzero(~mask), np.flatnonzero(mask)


def score(y: np.ndarray, p: np.ndarray) -> dict[str, float]:
    binary = (y > K.BINDER_THRESHOLD).astype(int)
    return {
        "pearson": round(float(pearsonr(y, p).statistic), 4),
        "spearman": round(float(spearmanr(y, p).statistic), 4),
        "auc": round(K.auc(binary, p), 4),
        "n_test": int(len(y)),
        "n_binders_test": int(binary.sum()),
    }


def fit_cross(df: pd.DataFrame, axis: str, seed: int, blind: bool = False) -> list[dict]:
    """One model over all three proteins, protein identity entering as its wild-type site.

    On an lopo axis the held-out protein contributes no training row at all, so its score is a
    genuine unseen-protein number. It is reported per protein either way, because the three label
    scales differ by 3x and a pooled metric is close to a Qb metric.
    """
    t0 = time.time()
    sub = df.reset_index(drop=True)
    rbp = pd.read_csv(RBPS)
    Xa = K.encode_whole_library(sub.aptamer_rna.tolist(), sub.structure.tolist())
    Xp = K.encode_proteins(sub.rbp.tolist(), rbp)
    if blind:
        # THE CONTROL THAT DECIDES WHETHER ANY TRANSFER HAPPENED. On an lopo axis the held-out
        # protein's test sites are nearly all present in training under the other two proteins,
        # so a model can score well by learning an aptamer main effect and never consulting the
        # protein at all. Zeroing the protein side keeps every other thing equal and makes that
        # the only strategy available. A cross model that does not beat this learned nothing
        # about proteins.
        Xp = np.zeros_like(Xp)
    y = sub.rscore.to_numpy(dtype=np.float64)
    tr, te = make_split(sub, axis, seed)
    hp = dict(K.KATZ_WL_HP)
    model = K.KatzCrossCNN(hp, seed=seed).fit((Xa[tr], Xp[tr]), y[tr])
    pred = model.predict((Xa[te], Xp[te]))
    wall = round(time.time() - t0, 1)
    name = "blind" if blind else "cross"

    rows = []
    prot_te = sub.rbp.to_numpy()[te]
    for p in ["ALL"] + sorted(set(prot_te)):
        m = np.ones(len(te), dtype=bool) if p == "ALL" else (prot_te == p)
        if m.sum() < 30:
            continue
        row = {"model": name, "protein": p, "axis": axis, "seed": seed,
               "n_train": int(len(tr)), **score(y[te][m], pred[m]),
               "hp": json.dumps(hp), "wall_s": wall}
        rows.append(row)
        print(f"  {name} {p:4s} {axis:20s} s{seed}  n_tr={row['n_train']:5d} "
              f"n_te={row['n_test']:5d}  pearson={row['pearson']:+.3f}  "
              f"spearman={row['spearman']:+.3f}  auc={row['auc']:.3f}"
              + (f"  [{wall}s]" if p == "ALL" else ""))
    return rows


def fit_one(kind: str, protein: str, sub: pd.DataFrame, axis: str, seed: int) -> dict:
    t0 = time.time()
    if kind == "wt":
        L = K.WT_LENGTH[protein]
        sub = sub[sub.site_length == L].reset_index(drop=True)
        X = K.encode_wt_specific(sub.aptamer_rna.tolist())
        hp = dict(K.KATZ_WT_HP[protein])
        model_cls = K.KatzMLP
    else:
        sub = sub.reset_index(drop=True)
        X = K.encode_whole_library(sub.aptamer_rna.tolist(), sub.structure.tolist())
        hp = dict(K.KATZ_WL_HP)
        model_cls = K.KatzCNN
    y = sub.rscore.to_numpy(dtype=np.float64)
    tr, te = make_split(sub, axis, seed)
    model = model_cls(hp, seed=seed).fit(X[tr], y[tr])
    pred = model.predict(X[te])
    row = {
        "model": kind, "protein": protein, "axis": axis, "seed": seed,
        "n_train": int(len(tr)), **score(y[te], pred),
        "hp": json.dumps(hp), "wall_s": round(time.time() - t0, 1),
    }
    print(f"  {kind:3s} {protein:4s} {axis:20s} s{seed}  "
          f"n_tr={row['n_train']:5d} n_te={row['n_test']:5d}  "
          f"pearson={row['pearson']:+.3f}  spearman={row['spearman']:+.3f}  "
          f"auc={row['auc']:.3f}  [{row['wall_s']}s]")
    return row


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default="both",
                    choices=["wt", "wl", "cross", "blind", "both", "all"])
    ap.add_argument("--axis", default="random", help="one axis, a comma list, or 'all'")
    ap.add_argument("--seeds", default="0")
    ap.add_argument("--proteins", default="PP7,MS2,Qb")
    args = ap.parse_args()

    seeds = [int(s) for s in args.seeds.split(",")]
    kinds = {"both": ["wt", "wl"],
             "all": ["wt", "wl", "cross", "blind"]}.get(args.model, [args.model])
    proteins = [p.strip() for p in args.proteins.split(",")]
    if args.axis == "all":
        axes = list(CROSS_AXES) if set(kinds) <= {"cross", "blind"} else list(AXES)
    else:
        axes = [a.strip() for a in args.axis.split(",")]
    bad = [a for a in axes if a not in CROSS_AXES]
    if bad:
        raise SystemExit(f"unknown axis {bad}; have {CROSS_AXES}")
    if not (set(kinds) & {"cross", "blind"}) and any(a in LOPO for a in axes):
        raise SystemExit("the lopo axes need --model cross: a per-protein model, which is what "
                         "the paper fits, has no protein to hold out")

    df = load()
    print(f"\n{len(df)} (site, protein) measurements, {df.aptamer_id.nunique()} sites")
    for p in proteins:
        s = df[df.rbp == p]
        print(f"  {p:4s} n={len(s):5d}  binders={(s.rscore > K.BINDER_THRESHOLD).sum():5d} "
              f"({(s.rscore > K.BINDER_THRESHOLD).mean():.3f})  "
              f"rscore sd={s.rscore.std():.1f}  WT-length subset n="
              f"{(s.site_length == K.WT_LENGTH[p]).sum():5d}")

    label = {"wt": "WT-specific MLP, per protein",
             "wl": "whole-library CNN, per protein",
             "cross": "cross-protein CNN, protein as its wild-type site (beyond the paper)",
             "blind": "CONTROL: same model, protein side zeroed -- cannot know which protein"}
    rows = []
    for kind in kinds:
        print(f"\n--- {kind} model ({label[kind]}) ---")
        for axis in axes:
            for seed in seeds:
                if kind in ("cross", "blind"):
                    rows += fit_cross(df[df.rbp.isin(proteins)], axis, seed,
                                      blind=(kind == "blind"))
                else:
                    if axis in LOPO:
                        continue
                    for p in proteins:
                        rows.append(fit_one(kind, p, df[df.rbp == p], axis, seed))

    res = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%dT%H%M%S")
    path = OUT / f"katz_{stamp}.csv"
    res.to_csv(path, index=False)

    print("\n=== mean over seeds ===")
    piv = res.groupby(["model", "axis", "protein"])[["pearson", "spearman", "auc"]].mean().round(3)
    print(piv.to_string())
    print("\npublished, for comparison:")
    for k in kinds:
        if k in PUBLISHED:
            print(f"  {k}: {PUBLISHED[k]['note']}")
        else:
            print(f"  {k}: nothing published -- the paper fits one model per protein, so an "
                  f"unseen-protein number has no published counterpart")
    print("\nnote: this dataset carries one spacer context of the paper's two, so roughly half "
          "the rows per protein.\nwrote", path)


if __name__ == "__main__":
    main()
