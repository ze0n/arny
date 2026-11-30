"""Load and profile the aptamer x protein pair table."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


def load(cfg: dict[str, Any], path: str | Path | None = None) -> pd.DataFrame:
    d = cfg["data"]
    df = pd.read_csv(path or d["path"])
    leak = [c for c in df.columns if c.startswith(d["drop_prefix"])]
    df.attrs["ground_truth_cols"] = leak
    df.attrs["ground_truth"] = df[leak].copy() if leak else pd.DataFrame(index=df.index)
    df = df.drop(columns=leak)
    for col in (d["aptamer_col"], d["protein_col"]):
        df[col] = df[col].astype(str).str.strip().str.upper()
    df[d["aptamer_col"]] = df[d["aptamer_col"]].str.replace("T", "U", regex=False)
    if d.get("dedupe", True):
        before = len(df)
        df = df.drop_duplicates(subset=[d["aptamer_col"], d["protein_col"]], keep="first")
        if len(df) < before:
            print(f"  deduped {before - len(df)} duplicate pairs")
    if d.get("drop_censored") and "censored" in df.columns:
        before = len(df)
        df = df[df["censored"] == 0]
        print(f"  dropped {before - len(df)} censored rows")
    df = df.reset_index(drop=True)
    if d.get("shuffle_labels"):
        rng = np.random.default_rng(cfg.get("seed", 0))
        perm = rng.permutation(len(df))
        for c in [d["y_col"]] + [c for c in df.columns if c.startswith("rep") and c[3:].isdigit()]:
            df[c] = df[c].to_numpy()[perm]
        print("  !! NEGATIVE CONTROL: labels shuffled. Any score above ~0 is a bug, not a result.")
    y = df[d["y_col"]].to_numpy(dtype=np.float64)
    t = d.get("y_transform", "none")
    if t == "rank":
        df["_y"] = pd.Series(y).rank(pct=True).to_numpy()
    elif t == "logit":
        lo, hi = np.nanmin(y), np.nanmax(y)
        p = np.clip((y - lo) / (hi - lo + 1e-12), 1e-3, 1 - 1e-3)
        df["_y"] = np.log(p / (1 - p))
    else:
        df["_y"] = y
    return df


def profile(df: pd.DataFrame, cfg: dict[str, Any]) -> dict[str, Any]:
    """Hour-0 data dossier. Print it, paste it into prompts/protocol.md section 2."""
    d = cfg["data"]
    apt, prot, y = d["aptamer_col"], d["protein_col"], d["y_col"]
    n_apt, n_prot = df[apt].nunique(), df[prot].nunique()
    lengths_r = df[apt].str.len()
    lengths_p = df[prot].str.len()
    info: dict[str, Any] = {
        "n_pairs": len(df),
        "n_unique_aptamers": int(n_apt),
        "n_unique_proteins": int(n_prot),
        "matrix_fill": round(len(df) / max(1, n_apt * n_prot), 4),
        "rna_len_min_max": (int(lengths_r.min()), int(lengths_r.max())),
        "prot_len_min_max": (int(lengths_p.min()), int(lengths_p.max())),
        "y_mean": round(float(df[y].mean()), 4),
        "y_sd": round(float(df[y].std()), 4),
        "y_min_max": (round(float(df[y].min()), 4), round(float(df[y].max()), 4)),
    }
    if "censored" in df.columns:
        info["censored_frac"] = round(float(df["censored"].mean()), 4)
    reps = [c for c in df.columns if c.startswith("rep") and c[3:].isdigit()]
    if len(reps) >= 2:
        a, b = df[reps[0]].to_numpy(), df[reps[1]].to_numpy()
        info["replicate_ceiling_pearson"] = round(float(np.corrcoef(a, b)[0, 1]), 4)
    if "plate" in df.columns:
        pm = df.groupby("plate")[y].mean()
        info["plate_effect_range"] = round(float(pm.max() - pm.min()), 4)
    per_prot = df.groupby(prot)[y].mean()
    info["per_protein_mean_sd"] = round(float(per_prot.std()), 4)
    info["suspect_dead_proteins"] = ",".join(suspect_dead(df, cfg)) or "none"
    if info["n_unique_proteins"] < 20:
        info["WARNING"] = (
            f"only {info['n_unique_proteins']} distinct proteins -- an unseen-protein claim is "
            "not supportable; report it as near-baseline and say so"
        )
    return info


def suspect_dead(df: pd.DataFrame, cfg: dict[str, Any], top: float = 0.85, spread: float = 0.35) -> list[str]:
    """Proteins that read bright for EVERY aptamer, with little spread.

    The classic confounder: "does not express" looks identical to "binds nothing". This heuristic
    flags both and cannot separate them -- which is itself the honest finding. Separating them
    needs an expression control, i.e. a question for the organizers, not for the model.
    """
    d = cfg["data"]
    key = d["protein_id_col"] if d.get("protein_id_col") in df.columns else d["protein_col"]
    g = df.groupby(key)[d["y_col"]].agg(["mean", "std", "size"])
    if len(g) < 5:
        return []
    hit = (g["mean"].rank(pct=True) > top) & (g["std"].rank(pct=True) < spread)
    return [str(i) for i in g.index[hit]]


def print_profile(info: dict[str, Any]) -> None:
    print("\n--- data dossier ---")
    for k, v in info.items():
        print(f"  {k:28s} {v}")
