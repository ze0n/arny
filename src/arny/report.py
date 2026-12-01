"""Tables and paired comparisons, generated from runs/log.csv -- never from memory.

    python -m arny.report                          # the ablation matrix
    python -m arny.report --compare A B            # paired bootstrap of two run_ids
    python -m arny.report --matrix                 # recipe x axis pivot, the headline slide
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from . import metrics as metmod

LOG = Path("runs/log.csv")

#: must match arny.splits.AXES, ordered easiest -> hardest
AXIS_ORDER = ("random", "unseen_aptamer", "unseen_design", "unseen_wt_shell",
              "unseen_protein", "unseen_both")


def is_control(run_id: str, runs_dir: Path = Path("runs/configs")) -> bool:
    """True if this run shuffled its labels. A control is not a result and must never be
    averaged into one -- it is the lowest number in the file and it drags every mean it
    touches toward zero while looking like an ordinary row."""
    import json

    f = runs_dir / f"{run_id}.json"
    if not f.exists():
        return False
    try:
        return bool(json.loads(f.read_text()).get("data", {}).get("shuffle_labels"))
    except Exception:
        return False


def drop_controls(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Split the log into (results, controls)."""
    if "run_id" not in df.columns:
        return df, df.iloc[0:0]
    m = df["run_id"].astype(str).map(is_control)
    return df[~m].copy(), df[m].copy()


def load_log(path: Path = LOG) -> pd.DataFrame:
    df = pd.read_csv(path)
    for c in ("spearman", "pearson", "rmse", "replicate_ceiling"):
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def recipe_matrix(df: pd.DataFrame, metric: str = "spearman") -> pd.DataFrame:
    df = df.copy()
    # The recipe key MUST be the config hash. Keying on model+features silently merges runs that
    # differ in anything else -- e.g. a shuffled-label control averaged into its own baseline,
    # which is how a broken pipeline passes review.
    #
    # It must ALSO include git_commit. A result's identity is (what was configured, WHICH CODE ran
    # it) and config_hash covers only the first half. Fixing a bug in the feature builders does not
    # change any config, so the buggy runs and their corrected re-runs share a config_hash, land in
    # the same cell, and get averaged into a number no version of the code ever produced. That is
    # the shuffled-control failure again, one level up. Splitting on commit makes the collision
    # visible as two rows instead of silently blending them -- see spanning_configs().
    df["recipe"] = (
        df["config_hash"].fillna("?").astype(str)
        + "@" + df["git_commit"].fillna("?").astype(str)
        + "  " + df["model"].fillna("")
        + " | " + df["features"].fillna("")
        + df["hypotheses"].fillna("").apply(lambda h: f" | {h}" if isinstance(h, str) and h else "")
    )
    if "holdout_protein" in df.columns:
        df["split_mode"] = df["split_mode"].astype(str) + df["holdout_protein"].fillna("").apply(
            lambda p: f"[->{p}]" if isinstance(p, str) and p else "")
    piv = df.pivot_table(index="recipe", columns="split_mode", values=metric, aggfunc="mean")
    order = [c for a in AXIS_ORDER for c in piv.columns if c == a or c.startswith(a + "[")]
    cols = order + [c for c in piv.columns if c not in order]
    piv = piv[cols]
    if "random" in piv.columns:
        for c in cols:
            if c != "random":
                piv[f"leak_vs_{c}"] = (piv["random"] - piv[c]).round(4)
    return piv.round(4)


def spanning_configs(df: pd.DataFrame) -> pd.DataFrame:
    """Configs whose runs span more than one git_commit -- i.e. the same experiment re-run after a
    code change. Each is a place where an older table showed a blended number, so they are worth
    printing above the matrix rather than leaving for a reader to notice."""
    g = (df.dropna(subset=["config_hash"])
           .groupby("config_hash")
           .agg(commits=("git_commit", lambda c: sorted(set(c.dropna()))),
                hyp=("hypotheses", lambda h: ",".join(sorted(set(h.dropna()))) or "-"),
                n=("run_id", "size")))
    g = g[g["commits"].apply(len) > 1]
    g["commits"] = g["commits"].apply(" ".join)
    return g


def compare(df: pd.DataFrame, a: str, b: str, metric: str = "spearman", n: int = 2000) -> dict:
    """Paired bootstrap on the shared test rows of two runs. The only honest way to rank recipes."""
    ra = df[df["run_id"] == a]
    rb = df[df["run_id"] == b]
    if ra.empty or rb.empty:
        raise SystemExit(f"run_id not found: {a if ra.empty else b}")
    pa = pd.read_csv(ra.iloc[0]["pred_path"])
    pb = pd.read_csv(rb.iloc[0]["pred_path"])
    m = pa.merge(pb, on="row", suffixes=("_a", "_b"))
    if m.empty:
        raise SystemExit("the two runs share no test rows -- compare runs on the SAME split and seed")
    if not (m["y_true_a"] == m["y_true_b"]).all():
        raise SystemExit("y_true disagrees between the runs -- different label transform?")
    out = metmod.paired_bootstrap(
        m["y_true_a"].to_numpy(), m["y_pred_a"].to_numpy(), m["y_pred_b"].to_numpy(),
        metric=metric, n=n,
    )
    out["n_shared_rows"] = len(m)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--log", type=Path, default=LOG)
    ap.add_argument("--metric", default="spearman")
    ap.add_argument("--compare", nargs=2, metavar=("RUN_A", "RUN_B"))
    ap.add_argument("--matrix", action="store_true")
    args = ap.parse_args()

    df = load_log(args.log)
    df, controls = drop_controls(df)
    print(f"{len(df)} runs in {args.log}  ({len(controls)} shuffled-label control(s) held out)")
    if len(controls):
        c = controls[args.metric].dropna()
        if len(c):
            worst = float(c.abs().max())
            print(f"  negative control {args.metric}: {', '.join(f'{v:+.4f}' for v in c)}"
                  f"   {'OK' if worst < 0.05 else '!! ABOVE 0.05 -- SOMETHING LEAKS'}")
    ceiling = df["replicate_ceiling"].dropna()
    if len(ceiling):
        print(f"replicate ceiling (spearman): {ceiling.iloc[-1]} -- the horizontal line on the "
              "slide. See metrics.replicate_ceiling: n=55, the CI is wide.")

    if args.compare:
        res = compare(df, args.compare[0], args.compare[1], args.metric)
        print(f"\npaired bootstrap, {args.metric}: B - A")
        for k, v in res.items():
            print(f"  {k:16s} {v}")
        print("  -> " + ("SIGNIFICANT at 95%" if res["significant"] else
                         "NOT significant: the CI contains 0. Do not put this on a slide as a win."))
        return

    span = spanning_configs(df)
    if len(span):
        print("\n--- WARNING: these configs were run under more than one commit ---")
        print("    The matrix below splits them by commit. The LATEST commit is the live result;")
        print("    earlier ones are superseded and must not be quoted or averaged in.")
        print(span.to_string())

    print(f"\n--- {args.metric} by recipe x split axis (mean over seeds) ---")
    print(recipe_matrix(df, args.metric).to_string())
    print("\n--- seed spread (sd), controls excluded ---")
    key = ["split_mode"] + (["holdout_protein"] if "holdout_protein" in df.columns else [])
    sp = df.copy()
    if "holdout_protein" in sp.columns:
        sp["holdout_protein"] = sp["holdout_protein"].fillna("")
    print(sp.groupby(key)[args.metric].agg(["mean", "std", "count"]).round(4).to_string())


if __name__ == "__main__":
    main()
