"""How many labels for a new protein buy how much accuracy, and what does that cost.

The setting: a new protein with a KNOWN wild-type binding site. The model does not generalise to
it -- `hypotheses/H00-published-baseline/results.md` shows a model handed the held-out protein's
wild-type site scores no better than one that cannot see the protein at all. So an ordered
library is the only source of protein-specific knowledge, and the question is how big it has to
be.

Three arms at every budget, because "fine-tune" hides a decomposition:

    zero-shot    trained on the two known proteins only, never sees the new one
    scratch      trained on the N new-protein labels alone
    finetune     the zero-shot model plus a RESIDUAL head fitted on the N new labels

The residual head is not a detail. There is no protein feature here -- with three proteins it
was shown to buy nothing -- so a model trained on pooled rows is a single function of the RNA
and CANNOT specialise: adding new-protein rows to the pool just reweights the same global
function. Measured that way, "fine-tuning" on 4,000 labels moved Spearman by +0.005, which says
nothing about the labels and everything about the formulation. Fitting a second model on the
residuals of the new protein's labels is what "fine-tune a frozen backbone" means for a linear
model, and it is the only arm that can express a protein-specific preference.

finetune - scratch is what the two known proteins are worth, in labels. finetune - zero-shot is
what the order is worth. Neither is visible if you only run the middle arm.

Selection strategies, all model-free -- a model that cannot represent the protein cannot rank
experiments for it:

    random       uniform from the pool
    family       round-robin over design_class: coverage of perturbation TYPES
    anatomy      round-robin over (upper stem, loop, bulge) cells

Evaluation is always the same locked rows: 30% of the new protein's design families, held out
before any selection, so no strategy can buy a near-duplicate of a test site.

    python scripts/design_budget.py --protein Qb
    python scripts/design_budget.py --protein Qb,MS2,PP7 --seeds 5

HARD LIMIT, and it shapes every conclusion: the dataset holds ~5,500 rows per protein, so the
curve is MEASURED only to ~4,000 -- roughly the first quoted tier. Anything above that is a
saturating fit extrapolated, and is reported as such.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from arny import anatomy as A  # noqa: E402

DATA = ROOT / "sources" / "data_set" / "interactions.csv"
OUT = ROOT / "runs" / "design"
TEST_FRAC = 0.30
RIDGE_LAMBDA = 30.0
#: the residual head sees far fewer rows than the backbone, so it is damped harder
RESID_LAMBDA = 100.0


# ------------------------------------------------------------------ data & features

def load() -> pd.DataFrame:
    df = pd.read_csv(DATA)
    agg = df.groupby(["aptamer_id", "rbp"], as_index=False).agg(
        rscore=("rscore", "median"),
        aptamer_rna=("aptamer_rna", "first"),
        structure=("structure", "first"),
        design_class=("design_class", "first"),
        suffix=("suffix", "first"),
        site_length=("site_length", "first"),
    )
    # Rank within protein. The three label scales differ by 3x (sd 9.9 / 20.9 / 33.1) and the
    # only thing protein identity was ever shown to buy is that scale, so removing it up front
    # keeps the experiment about shape rather than about calibration.
    agg["y"] = agg.groupby("rbp")["rscore"].rank(pct=True)
    an = pd.DataFrame([A.parse(s) for s in agg.structure], index=agg.index)
    agg["us"] = an.upper_stem_bp
    agg["loop"] = an.loop_len
    agg["bulge"] = an.bulge5 + an.bulge3
    agg["cell"] = list(zip(agg.us, agg.loop, agg.bulge))
    return agg


def kmer_matrix(seqs: list[str], ks=(3, 4)) -> np.ndarray:
    from itertools import product
    blocks = []
    for k in ks:
        vocab = {"".join(p): i for i, p in enumerate(product("ACGU", repeat=k))}
        X = np.zeros((len(seqs), len(vocab)), dtype=np.float32)
        for r, s in enumerate(seqs):
            d = max(1, len(s) - k + 1)
            for i in range(len(s) - k + 1):
                j = vocab.get(s[i:i + k])
                if j is not None:
                    X[r, j] += 1.0 / d
        blocks.append(X)
    return np.hstack(blocks)


def build_features(df: pd.DataFrame) -> np.ndarray:
    seqs = df.aptamer_rna.str.upper().str.replace("T", "U", regex=False).tolist()
    km = kmer_matrix(seqs)
    an = pd.DataFrame([A.features(s, ss) for s, ss in zip(seqs, df.structure)]).fillna(0.0)
    extra = pd.DataFrame({
        "len": df.site_length.to_numpy(float),
        "suf_T": (df.suffix == "T").to_numpy(float),
        "suf_CT": (df.suffix == "CT").to_numpy(float),
    })
    X = np.hstack([km, an.to_numpy(np.float32), extra.to_numpy(np.float32)])
    return np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)


# ------------------------------------------------------------------ model

def ridge_fit(X: np.ndarray, y: np.ndarray, lam: float = RIDGE_LAMBDA):
    """Closed-form ridge on standardised features. numpy only -- sklearn is not installed."""
    mu, sd = X.mean(0), X.std(0) + 1e-8
    Z = (X - mu) / sd
    ym = y.mean()
    n, p = Z.shape
    if p <= n:
        Aa = Z.T @ Z + lam * np.eye(p)
        w = np.linalg.solve(Aa, Z.T @ (y - ym))
    else:                                      # dual form when features outnumber rows
        K = Z @ Z.T + lam * np.eye(n)
        w = Z.T @ np.linalg.solve(K, y - ym)
    return mu, sd, w, ym


def ridge_predict(model, X):
    mu, sd, w, ym = model
    return ((X - mu) / sd) @ w + ym


#: lambda grid for the in-batch cross-validation. The top of the grid is deliberately huge: at
#: a large enough lambda the residual head is identically zero and `finetune` falls back to
#: `zero-shot`, so a head that cannot help is allowed to do nothing instead of doing harm.
LAM_GRID = (10.0, 32.0, 100.0, 316.0, 1e3, 3.16e3, 1e4, 1e5, 1e6, 1e8)


def ridge_fit_cv(X: np.ndarray, y: np.ndarray, rng, folds: int = 4, grid=LAM_GRID):
    """Ridge with lambda chosen by k-fold CV on the rows given.

    Without this the arm measures the choice of lambda rather than the value of the labels: a
    residual head fitted at a fixed lambda scored BELOW the zero-shot model it was correcting,
    which is a tuning failure dressed as a finding.
    """
    n = len(y)
    if n < folds * 2:
        return ridge_fit(X, y, lam=max(grid))
    order = rng.permutation(n)
    cuts = np.array_split(order, folds)
    best, best_lam = -np.inf, max(grid)
    for lam in grid:
        err = 0.0
        for f in range(folds):
            te = cuts[f]
            tr = np.concatenate([cuts[g] for g in range(folds) if g != f])
            m = ridge_fit(X[tr], y[tr], lam=lam)
            err -= float(np.mean((ridge_predict(m, X[te]) - y[te]) ** 2))
        if err > best:
            best, best_lam = err, lam
    return ridge_fit(X, y, lam=best_lam)


# ------------------------------------------------------------------ selection

def round_robin(pool: pd.DataFrame, key: str, n: int, rng) -> np.ndarray:
    groups = {k: list(rng.permutation(v)) for k, v in pool.groupby(key).groups.items()}
    order = sorted(groups, key=lambda k: -len(groups[k]))
    pick: list = []
    while len(pick) < n:
        moved = False
        for k in order:
            if groups[k] and len(pick) < n:
                pick.append(groups[k].pop())
                moved = True
        if not moved:
            break
    return np.array(pick)


def select(pool: pd.DataFrame, strategy: str, n: int, rng) -> np.ndarray:
    if n <= 0:
        return np.array([], dtype=pool.index.dtype)
    n = min(n, len(pool))
    if strategy == "random":
        return rng.choice(pool.index.to_numpy(), size=n, replace=False)
    if strategy == "family":
        return round_robin(pool, "design_class", n, rng)
    if strategy == "anatomy":
        return round_robin(pool, "cell", n, rng)
    raise ValueError(strategy)


def coverage(batch: pd.DataFrame, test: pd.DataFrame) -> dict:
    return {
        "n_cells": int(batch.cell.nunique()),
        "n_families": int(batch.design_class.nunique()),
        "cell_cover": float(test.cell.isin(set(batch.cell)).mean()) if len(batch) else 0.0,
        "y_iqr": float(batch.y.quantile(.75) - batch.y.quantile(.25)) if len(batch) else 0.0,
    }


# ------------------------------------------------------------------ one experiment

def run_protein(df: pd.DataFrame, X: np.ndarray, new: str, budgets, strategies, seeds):
    others = df.index[df.rbp != new].to_numpy()
    sub = df[df.rbp == new]
    rows = []
    for seed in seeds:
        rng = np.random.default_rng(seed)
        fams = rng.permutation(sub.design_class.unique())
        held, acc = set(), 0
        for f in fams:
            if acc >= TEST_FRAC * len(sub):
                break
            held.add(f)
            acc += int((sub.design_class == f).sum())
        test = sub[sub.design_class.isin(held)]
        pool = sub[~sub.design_class.isin(held)]
        yt = test.y.to_numpy()
        Xt = X[test.index.to_numpy()]

        # zero-shot: the other two proteins only
        m = ridge_fit(X[others], df.y.to_numpy()[others])
        rho0 = spearmanr(yt, ridge_predict(m, Xt)).statistic
        rows.append(dict(protein=new, seed=seed, strategy="-", arm="zero-shot", n=0,
                         rho=rho0, n_pool=len(pool), n_test=len(test),
                         **coverage(pool.iloc[:0], test)))

        for strat in strategies:
            for n in budgets:
                if n == 0 or n > len(pool):
                    continue
                idx = select(pool, strat, n, np.random.default_rng(seed * 1000 + n))
                batch = df.loc[idx]
                cov = coverage(batch, test)
                tr_idx = np.asarray(idx)
                cvr = np.random.default_rng(seed * 7919 + n)
                # scratch: the ordered library alone
                ms = ridge_fit_cv(X[tr_idx], df.y.to_numpy()[tr_idx], cvr)
                rs = spearmanr(yt, ridge_predict(ms, Xt)).statistic
                # finetune: frozen backbone + a residual head on the new protein's labels.
                # Pooling instead would leave the model unable to specialise at all.
                resid = df.y.to_numpy()[tr_idx] - ridge_predict(m, X[tr_idx])
                mh = ridge_fit_cv(X[tr_idx], resid, cvr)
                rf = spearmanr(yt, ridge_predict(m, Xt) + ridge_predict(mh, Xt)).statistic
                # pooled: the naive reading, kept so the difference is on the record
                both = np.concatenate([others, tr_idx])
                mp = ridge_fit(X[both], df.y.to_numpy()[both])
                rp = spearmanr(yt, ridge_predict(mp, Xt)).statistic
                for arm, rho in (("scratch", rs), ("finetune", rf), ("pooled", rp)):
                    rows.append(dict(protein=new, seed=seed, strategy=strat, arm=arm, n=n,
                                     rho=float(rho), n_pool=len(pool), n_test=len(test), **cov))
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--protein", default="Qb", help="comma list, or 'all'")
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--budgets", default="100,250,500,1000,2000,3000,4000")
    args = ap.parse_args()

    df = load()
    t0 = time.time()
    X = build_features(df)
    print(f"{len(df)} measurements, {X.shape[1]} features, built in {time.time()-t0:.1f}s")
    for p in ("PP7", "MS2", "Qb"):
        s = df[df.rbp == p]
        print(f"  {p:4s} n={len(s):5d}  families={s.design_class.nunique():2d}  "
              f"anatomy cells={s.cell.nunique():3d}")

    proteins = ["PP7", "MS2", "Qb"] if args.protein == "all" else args.protein.split(",")
    budgets = [int(b) for b in args.budgets.split(",")]
    seeds = list(range(args.seeds))
    rows = []
    for p in proteins:
        t = time.time()
        rows += run_protein(df, X, p, budgets, ("random", "family", "anatomy"), seeds)
        print(f"  {p}: done in {time.time()-t:.0f}s")

    res = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"budget_{time.strftime('%Y%m%dT%H%M%S')}.csv"
    res.to_csv(path, index=False)

    print("\n=== Spearman on the locked test families, mean over seeds ===")
    zs = res[res.arm == "zero-shot"].groupby("protein").rho.mean()
    for p in proteins:
        print(f"\n  {p}   zero-shot (no labels at all): {zs[p]:+.3f}")
        piv = (res[(res.protein == p) & (res.arm != "zero-shot")]
               .pivot_table(index="n", columns=["arm", "strategy"], values="rho")
               .round(3))
        print(piv.to_string())
    print(f"\nwrote {path}")


if __name__ == "__main__":
    main()
