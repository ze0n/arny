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


def replicate_ceiling(df, prefix: str = "rep") -> float | None:
    """Correlation between replicates: the upper bound no model can beat. Put it on the slide."""
    reps = [c for c in df.columns if c.startswith(prefix) and c[len(prefix) :].isdigit()]
    if len(reps) < 2:
        return None
    vals = [pearson(df[reps[i]].to_numpy(), df[reps[j]].to_numpy())
            for i in range(len(reps)) for j in range(i + 1, len(reps))]
    return round(float(np.mean(vals)), 4)
