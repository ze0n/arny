"""Metrics, paired comparison, and the replicate ceiling.

Rule: a hypothesis is judged on a PAIRED bootstrap of the delta on identical folds, never on
two independently-run numbers. With a noisy metric and 20 hypotheses, unpaired comparison
manufactures winners.
"""
from __future__ import annotations

import numpy as np


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    try:
        from scipy.stats import spearmanr

        r = spearmanr(a, b).statistic
        return float(r)
    except Exception:
        ra = np.argsort(np.argsort(a)).astype(float)
        rb = np.argsort(np.argsort(b)).astype(float)
        ra -= ra.mean()
        rb -= rb.mean()
        den = np.sqrt((ra**2).sum() * (rb**2).sum())
        return float((ra * rb).sum() / den) if den else float("nan")


def pearson(a: np.ndarray, b: np.ndarray) -> float:
    if a.std() == 0 or b.std() == 0:
        return float("nan")
    return float(np.corrcoef(a, b)[0, 1])


def rmse(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.sqrt(np.mean((a - b) ** 2)))


FUNCS = {"spearman": spearman, "pearson": pearson, "rmse": rmse}


def evaluate(y_true: np.ndarray, y_pred: np.ndarray, names: list[str]) -> dict[str, float]:
    return {n: round(FUNCS[n](y_pred, y_true), 4) for n in names if n in FUNCS}


def paired_bootstrap(
    y_true: np.ndarray,
    pred_a: np.ndarray,
    pred_b: np.ndarray,
    metric: str = "spearman",
    n: int = 1000,
    seed: int = 0,
) -> dict[str, float]:
    """CI of metric(b) - metric(a) resampling the SAME test rows for both. Positive favours b."""
    fn = FUNCS[metric]
    rng = np.random.default_rng(seed)
    m = len(y_true)
    deltas = np.empty(n)
    for i in range(n):
        idx = rng.integers(0, m, m)
        deltas[i] = fn(pred_b[idx], y_true[idx]) - fn(pred_a[idx], y_true[idx])
    lo, hi = np.percentile(deltas, [2.5, 97.5])
    return {
        "delta": round(float(fn(pred_b, y_true) - fn(pred_a, y_true)), 4),
        "ci_lo": round(float(lo), 4),
        "ci_hi": round(float(hi), 4),
        "p_gt_0": round(float((deltas > 0).mean()), 4),
        "significant": bool(lo > 0 or hi < 0),
    }


def replicate_ceiling(df, cfg: dict | None = None, n_boot: int = 2000, seed: int = 0) -> dict | None:
    """The noise ceiling from the 55 `replicate_group` sets. Put it on the slide.

    Honest warning, and worth saying out loud to a jury: with 55 groups the ceiling is not a
    number, it is a range, and the estimator you pick moves it more than most modelling
    choices do. On this file:

        all within-group pairs, symmetrised   rho ~ 0.79
        one random pair per group             rho ~ 0.51
        first two members per group           rho ~ 0.67
        the dataset README quotes             rho = 0.757, 95% CI 0.616-0.851

    We report the symmetrised all-pairs estimate, which weights a group measured 8 times more
    than one measured twice, and we report the CI, which is wide. The attenuation correction
    sqrt(rho) is the bound on what a PERFECT model could score against a single noisy
    measurement -- about 0.87, against published models near 0.5.
    """
    reps = df.attrs.get("replicate_rows")
    if reps is None or len(reps) == 0:
        return None
    ycol = (cfg or {}).get("data", {}).get("y_col", "rscore")
    clip = (cfg or {}).get("data", {}).get("y_clip")

    a: list[float] = []
    b: list[float] = []
    for _, sub in reps.groupby("replicate_group"):
        v = sub[ycol].to_numpy(dtype=float)
        for i in range(len(v)):
            for j in range(i + 1, len(v)):
                a += [v[i], v[j]]
                b += [v[j], v[i]]
    A, B = np.asarray(a), np.asarray(b)
    if clip:
        A, B = np.clip(A, clip[0], clip[1]), np.clip(B, clip[0], clip[1])
    rho = spearman(A, B)

    rng = np.random.default_rng(seed)
    groups = list(reps.groupby("replicate_group"))
    boot = []
    for _ in range(n_boot):                     # resample GROUPS, not pairs: pairs are nested
        pick = rng.integers(0, len(groups), len(groups))
        xa: list[float] = []
        xb: list[float] = []
        for g in pick:
            v = groups[g][1][ycol].to_numpy(dtype=float)
            for i in range(len(v)):
                for j in range(i + 1, len(v)):
                    xa += [v[i], v[j]]
                    xb += [v[j], v[i]]
        XA, XB = np.asarray(xa), np.asarray(xb)
        if clip:
            XA, XB = np.clip(XA, clip[0], clip[1]), np.clip(XB, clip[0], clip[1])
        boot.append(spearman(XA, XB))
    lo, hi = np.percentile(boot, [2.5, 97.5])

    thr = 3.5
    disagree = int(((A > thr) != (B > thr)).sum() // 2)
    return {
        "rho": round(float(rho), 4),
        "ci_lo": round(float(lo), 4),
        "ci_hi": round(float(hi), 4),
        "attenuated_bound": round(float(np.sqrt(max(rho, 0.0))), 4),
        "n_groups": int(reps["replicate_group"].nunique()),
        "n_pairs": len(A) // 2,
        "binder_call_disagreements": disagree,
    }
