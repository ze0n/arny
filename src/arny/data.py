"""Load, join and profile the Katz et al. screen as A51 redistributes it.

Two files, joined on the protein name: `interactions.rbp` -> `RBPs.name`.
`sources/data_set/README.md` is the authority for every claim in here.

The three things this module exists to stop:
  1. the label reaching a model as a feature (`ddg` was removed upstream; `replicate_group`,
     `variant_id` and the constant spacer columns are removed here),
  2. the 55 replicate groups being silently deduped away, which would delete the only
     estimate of the noise ceiling the dataset contains,
  3. `rscore`'s -249 tail being treated as "very weak binding" when it means the reporter
     went UP with induction, which is a different event.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

PROTEINS = ("PP7", "MS2", "Qb")
BINDER_THRESHOLD = 3.5          # published: positive-control mean minus one sd


def _wt_family(design_class: pd.Series) -> pd.Series:
    """`pp7_combs` -> `PP7`. `Control` -> NA. The wild type a variant was DESIGNED FROM."""
    fam = design_class.astype(str).str.split("_").str[0].str.lower()
    return fam.map({"pp7": "PP7", "ms2": "MS2", "qb": "Qb"})


def load(cfg: dict[str, Any], path: str | Path | None = None) -> pd.DataFrame:
    d = cfg["data"]
    inter = pd.read_csv(path or d["interactions"])
    rbps = pd.read_csv(d["rbps"])

    missing = set(inter["rbp"]) - set(rbps["name"])
    if missing:
        raise ValueError(f"rbp values absent from RBPs.csv: {sorted(missing)}")
    df = inter.merge(
        rbps[["name", "protein", "aa_seq", "nt_seq", "wt_binding_site_rna",
              "wt_binding_site_structure", "aa_length"]],
        left_on="rbp", right_on="name", how="left", validate="many_to_one",
    ).drop(columns=["name"])
    if len(df) != len(inter):
        raise AssertionError(f"join changed row count {len(inter)} -> {len(df)}")

    df["suffix"] = df["suffix"].fillna("")
    df[d["aptamer_col"]] = df[d["aptamer_col"]].astype(str).str.strip().str.upper()
    df[d["aptamer_col"]] = df[d["aptamer_col"]].str.replace("T", "U", regex=False)

    # --- the wild type this variant was designed from, and its distance to it ----------
    df["wt_family"] = _wt_family(df["design_class"])
    dist_col = {"PP7": "edit_dist_pp7", "MS2": "edit_dist_ms2", "Qb": "edit_dist_qb"}
    df["wt_dist"] = np.nan
    for fam, col in dist_col.items():
        m = df["wt_family"] == fam
        df.loc[m, "wt_dist"] = df.loc[m, col]
    # distance to the site of the protein actually being queried -- a different question
    df["query_wt_dist"] = np.nan
    for fam, col in dist_col.items():
        m = df["rbp"] == fam
        df.loc[m, "query_wt_dist"] = df.loc[m, col]
    df["is_cognate"] = (df["wt_family"] == df["rbp"]).astype(int)
    df["min_wt_dist"] = df[list(dist_col.values())].min(axis=1)

    # --- replicates: measure the ceiling BEFORE collapsing them ------------------------
    reps = df[df["replicate_group"].notna()].copy()
    mode = d.get("replicates", "aggregate")
    if mode == "aggregate":
        key = [d["aptamer_id_col"], d["protein_id_col"]]
        n_before = len(df)
        agg = df.groupby(key, as_index=False, sort=False).agg(
            **{d["y_col"]: (d["y_col"], "median")}, _n_obs=(d["y_col"], "size"))
        df = df.drop(columns=[d["y_col"]]).drop_duplicates(subset=key, keep="first")
        df = df.merge(agg, on=key, how="left", validate="one_to_one")
        if n_before != len(df):
            print(f"  replicates: {n_before} rows -> {len(df)} unique (aptamer_id, rbp) pairs "
                  f"(median of {int((df['_n_obs'] > 1).sum())} repeated pairs)")
    elif mode == "first":
        df = df.drop_duplicates(subset=[d["aptamer_id_col"], d["protein_id_col"]], keep="first")
        df["_n_obs"] = 1
    else:
        df["_n_obs"] = 1
    df = df.reset_index(drop=True)
    # pandas drops .attrs through merge/groupby, so attach these only once, at the end
    df.attrs["replicate_rows"] = reps
    df.attrs["n_replicate_groups"] = int(reps["replicate_group"].nunique())

    # --- leak guard --------------------------------------------------------------------
    # Columns a model must never see. Kept on df for analysis, recorded so features.build()
    # can assert it never touched them.
    df.attrs["forbidden_cols"] = list(d.get("drop_cols", []))

    if d.get("shuffle_labels"):
        rng = np.random.default_rng(cfg.get("seed", 0))
        df[d["y_col"]] = df[d["y_col"]].to_numpy()[rng.permutation(len(df))]
        print("  !! NEGATIVE CONTROL: labels shuffled. Any score above ~0 is a bug, not a result.")

    # --- the modelling target ----------------------------------------------------------
    y = df[d["y_col"]].to_numpy(dtype=np.float64)
    clip = d.get("y_clip")
    if clip:
        n_lo = int((y < clip[0]).sum())
        n_hi = int((y > clip[1]).sum())
        y = np.clip(y, clip[0], clip[1])
        df["_y_clipped"] = y
        if n_lo or n_hi:
            print(f"  y_clip {clip}: {n_lo} rows raised from below ({n_lo / len(y):.1%}), "
                  f"{n_hi} lowered from above")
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
    """Hour-0 data dossier. Print it before believing any model number."""
    d = cfg["data"]
    apt, prot, y = d["aptamer_col"], d["protein_id_col"], d["y_col"]
    yv = df[y]
    info: dict[str, Any] = {
        "n_rows": len(df),
        "n_unique_aptamer_id": int(df[d["aptamer_id_col"]].nunique()),
        "n_unique_aptamer_seq": int(df[apt].nunique()),
        "n_proteins": int(df[prot].nunique()),
        "rows_per_protein": df[prot].value_counts().to_dict(),
        "matrix_fill": round(len(df) / max(1, df[d["aptamer_id_col"]].nunique() * df[prot].nunique()), 4),
        "site_len_min_max": (int(df["site_length"].min()), int(df["site_length"].max())),
        "n_design_classes": int(df["design_class"].nunique()),
        "n_distinct_structures": int(df["structure"].nunique()),
        "y_min_max": (round(float(yv.min()), 2), round(float(yv.max()), 2)),
        "y_median": round(float(yv.median()), 3),
        "y_mean_sd": (round(float(yv.mean()), 3), round(float(yv.std()), 3)),
        "y_q01_q99": (round(float(yv.quantile(0.01)), 2), round(float(yv.quantile(0.99)), 2)),
        "binders_gt_3.5": df.loc[yv > BINDER_THRESHOLD, prot].value_counts().to_dict(),
        "binder_rate": round(float((yv > BINDER_THRESHOLD).mean()), 4),
        "frac_clipped_low": round(float((yv < (d.get("y_clip") or [-np.inf])[0]).mean()), 4),
        "wt_dist_median_max": (float(df["wt_dist"].median()), float(df["wt_dist"].max())),
        "frac_within_4_of_any_wt": round(float((df["min_wt_dist"] <= 4).mean()), 4),
        "n_replicate_groups": int(df.attrs.get("n_replicate_groups", 0)),
    }
    if "_n_obs" in df.columns:
        info["pairs_with_repeats"] = int((df["_n_obs"] > 1).sum())
    if df[prot].nunique() < 20:
        info["WARNING_protein_axis"] = (
            f"only {df[prot].nunique()} distinct proteins. 'unseen protein' is leave-one-out "
            "over three, not a held-out population: report it as three named transfers "
            "(PP7 / MS2 / Qb) with no error bar across proteins, and say so."
        )
    skew = float(yv.skew())
    if abs(skew) > 1:
        info["WARNING_label_skew"] = (
            f"rscore skew {skew:.2f}; the 1% tail reaches {yv.quantile(0.01):.0f}. "
            "Pearson on the raw label is dominated by that tail -- lead with Spearman."
        )
    return info


def print_profile(info: dict[str, Any]) -> None:
    print("\n--- data dossier ---")
    for k, v in info.items():
        if k.startswith("WARNING"):
            continue
        print(f"  {k:28s} {v}")
    for k, v in info.items():
        if k.startswith("WARNING"):
            print(f"  ! {k}: {v}")


def suspect_dead(df: pd.DataFrame, cfg: dict[str, Any], top: float = 0.85,
                 spread: float = 0.35) -> list[str]:
    """Proteins that read inert for EVERY aptamer, with little spread.

    The classic confounder: "does not express" looks identical to "binds nothing". The
    heuristic flags both and cannot separate them, which is itself the honest finding.

    On this dataset it always returns []: there are three proteins and all three have
    hundreds of binders (Qb 1402, PP7 978, MS2 673). Kept so the check is on the record as
    having been made rather than quietly dropped.
    """
    d = cfg["data"]
    key = d["protein_id_col"]
    g = df.groupby(key)[d["y_col"]].agg(["mean", "std", "size"])
    if len(g) < 5:
        return []
    hit = (g["mean"].rank(pct=True) > top) & (g["std"].rank(pct=True) < spread)
    return [str(i) for i in g.index[hit]]
