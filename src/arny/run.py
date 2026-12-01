"""One run = (config + hypothesis patches) x split axis x seed -> a row in runs/log.csv.

    python -m arny.run --axis all --seeds 0,1,2
    python -m arny.run --hyp H002,H007 --axis unseen_protein --set model.name=latent_affinity
    python -m arny.run --profile-only

Every run records its hypothesis set, config hash, git commit and dirty flag. Lineage is then a
groupby over runs/log.csv -- no graph database required.
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from . import config as cfgmod
from . import data as datamod
from . import features as featmod
from . import metrics as metmod
from . import models as modmod
from . import splits as splitmod

RUNS = Path("runs")
LOG = RUNS / "log.csv"
HEADER = [
    "run_id", "model", "features", "split_mode", "seed", "n_train", "n_test",
    "metric_name", "metric_value", "wall_s", "pred_path", "notes",
    "hypotheses", "config_hash", "git_commit", "dirty",
    "spearman", "pearson", "rmse", "replicate_ceiling", "y_transform", "timestamp",
    "holdout_protein", "y_clip", "n_features",
]


def git_state() -> tuple[str, int]:
    try:
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True,
                             text=True, check=True).stdout.strip()
        # Scope the dirty check to CODE. runs/ and data/ are OUTPUTS of the run itself, so
        # including them makes dirty=0 unreachable: appending to runs/log.csv dirties the tree
        # before the second run even starts. Found 2026-11-30 after a 159-run sweep logged
        # dirty=1 throughout while the only modified path was runs/log.csv.
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--", ":(exclude)runs", ":(exclude)data"],
            capture_output=True, text=True, check=True).stdout.strip()
        return sha, int(bool(dirty))
    except Exception:
        return "nogit", 0


def feature_tag(cfg: dict) -> str:
    f = cfg["features"]
    on = [k for k, v in f.items() if v is True]
    if f.get("rna_embedding"):
        on.append("rna_emb")
    if f.get("protein_embedding"):
        on.append("prot_emb")
    return "+".join(on) or "none"


#: a hypothesis may only be run once a human has moved it past `proposed`. The status lives in
#: ONE place -- the frontmatter -- so there is never a second file to disagree with it.
RUNNABLE_STATUS = ("validated", "tested")
#: `not_applicable` = the real dataset has no such column/knob. Blocked like `proposed`,
#: but for a reason that will not change, so --allow-proposed should not resurrect it silently.
DEAD_STATUS = ("not_applicable", "rejected")


def find_hypothesis(hid: str, folder: Path = Path("hypotheses")) -> Path:
    """Locate hypotheses/<hid>-<slug>/hypothesis.md (new layout) or <hid>-*.md (flat, legacy)."""
    for pat in (f"{hid}-*/hypothesis.md", f"{hid}/hypothesis.md", f"{hid}-*.md", f"{hid}.md"):
        hits = sorted(folder.glob(pat))
        if hits:
            return hits[0]
    raise FileNotFoundError(f"no hypothesis {hid} in {folder}/ (looked for {hid}-*/hypothesis.md)")


def load_hypotheses(ids: list[str], folder: Path = Path("hypotheses"),
                    allow_proposed: bool = False) -> list[dict[str, Any]]:
    """Read each hypothesis's frontmatter and return its `patch` dict, in the order given."""
    if not ids:
        return []
    import re

    patches = []
    for hid in ids:
        path = find_hypothesis(hid, folder)
        text = path.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        if not m:
            raise ValueError(f"{path} has no YAML frontmatter")
        try:
            import yaml

            meta = yaml.safe_load(m.group(1)) or {}
        except ImportError:
            raise ImportError("pyyaml is required to read hypothesis files")

        status = str(meta.get("status", "proposed"))
        if status in DEAD_STATUS:
            raise SystemExit(
                f"{hid} is status '{status}': the real dataset does not support it.\n"
                f"  Read the note at the top of {path}. --allow-proposed does not override this."
            )
        if status not in RUNNABLE_STATUS and not allow_proposed:
            raise SystemExit(
                f"{hid} is status '{status}'. Only {'/'.join(RUNNABLE_STATUS)} run by default.\n"
                f"  Promote it in {path} (status: validated), or pass --allow-proposed to"
                f" run it anyway as an exploratory shot."
            )
        # `requires` is a capability assertion, not a code copy: it names the config values this
        # hypothesis needs to exist. Without it a missing knob silently runs the DEFAULT model and
        # logs a number that looks fine and means nothing.
        for req in meta.get("requires") or []:
            key, _, want = str(req).partition("=")
            have = cfgmod.get_dotted(cfgmod.BASE, key.strip(), "<missing>")
            if have == "<missing>":
                raise SystemExit(f"{hid} requires config key '{key.strip()}', absent in this build")
            if want and want.strip() not in str(meta.get("patch", {}).get(key.strip(), want)):
                pass  # the patch supplies the value; presence of the key is what we check

        patch = meta.get("patch") or {}
        if not patch:
            print(f"  ! {hid} has an empty patch -- it cannot be tested automatically")
        print(f"  {hid} [{status}] {meta.get('title', '')}")
        patches.append(patch)
    return patches


def _flatten(d: dict, prefix: str = "") -> dict:
    out: dict[str, Any] = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out.update(_flatten(v, f"{prefix}{k}."))
        else:
            out[f"{prefix}{k}"] = v
    return out


def _mlflow_open(cfg: dict, run_id: str, sha: str, sinfo: dict):
    """Start an MLflow run and return it, or None if tracking is unavailable.

    Tracking URI: MLFLOW_TRACKING_URI if set (point it at the server from
    scripts/mlflow_server.sh, e.g. http://100.x.y.z:5000), else the local sqlite file.
    Going through the server means the UI updates live and only one process writes the DB,
    which is what prevents "database is locked".
    """
    try:
        import os

        import mlflow

        Path("runs").mkdir(exist_ok=True)
        mlflow.set_tracking_uri(
            os.environ.get("MLFLOW_TRACKING_URI")
            or f"sqlite:///{Path('runs/mlflow.db').resolve()}"
        )
        mlflow.set_experiment("interfacehack")
        active = mlflow.start_run(run_name=run_id)
        mlflow.log_params({k: str(v)[:250] for k, v in _flatten(cfg).items()})
        mlflow.set_tags({
            "hypotheses": cfg.get("_hypotheses", ""), "git": sha,
            "axis": cfg["split"]["axis"], "model": cfg["model"]["name"],
            "n_train": sinfo["n_train"], "n_test": sinfo["n_test"],
        })
        return active
    except Exception as exc:
        print(f"  (mlflow unavailable, continuing without it: {exc})")
        return None


def _live_logger(mlf):
    """Callback handed to a long fit so its loss curve is watchable while it runs."""
    def log(step: int, **values) -> None:
        try:
            import mlflow

            mlflow.log_metrics({k: float(v) for k, v in values.items()}, step=step)
        except Exception:
            pass

    return log


def _mlflow_close(mlf, scores: dict | None = None, extra: dict | None = None,
                  artifact: Path | None = None, status: str = "FINISHED") -> None:
    if mlf is None:
        return
    try:
        import mlflow

        if scores:
            mlflow.log_metrics({k: v for k, v in scores.items() if v is not None})
        if extra:
            mlflow.log_metrics({k: float(v) for k, v in extra.items() if v is not None})
        if artifact is not None and Path(artifact).exists():
            mlflow.log_artifact(str(artifact))
        mlflow.end_run(status=status)
    except Exception as exc:
        print(f"  (mlflow close failed: {exc})")
        try:
            import mlflow

            mlflow.end_run(status="FAILED")
        except Exception:
            pass


def one_run(cfg: dict, df: pd.DataFrame, repl_ceiling: dict | None, mlflow_on: bool) -> dict:
    t0 = time.time()
    train, test, sinfo = splitmod.make_split(df, cfg)
    if len(test) == 0:
        raise RuntimeError(f"axis {cfg['split']['axis']} produced an empty test set")
    X, names = featmod.build(df, cfg)
    y = df["_y"].to_numpy(dtype=np.float32)
    y_raw = df[cfg["data"]["y_col"]].to_numpy(dtype=np.float64)
    chash = cfgmod.config_hash(cfg)
    sha, dirty = git_state()
    # run_id carries the short SHA: without it two code versions share a filename and the
    # earlier run's predictions are silently overwritten by the later one.
    run_id = f"{cfg['split']['axis']}-{cfg['model']['name']}-{chash}-{sha}-s{cfg['seed']}"

    # Open the MLflow run BEFORE fitting: the run then shows up in the UI as RUNNING, with its
    # params and its per-epoch loss, instead of appearing only once everything is finished.
    # That is the difference between a dashboard you can watch and a dashboard you can read.
    mlf = _mlflow_open(cfg, run_id, sha, sinfo) if mlflow_on else None
    live = _live_logger(mlf) if mlf else None
    try:
        model, backend = modmod.fit(X[train], y[train], cfg, on_epoch=live)
        pred = np.asarray(model.predict(X[test]), dtype=np.float64)
        scores = metmod.evaluate(y_raw[test], pred, cfg["eval"]["metrics"])
    except BaseException:
        _mlflow_close(mlf, status="FAILED")
        raise
    wall = round(time.time() - t0, 1)

    (RUNS / "configs").mkdir(parents=True, exist_ok=True)
    (RUNS / "preds").mkdir(parents=True, exist_ok=True)
    (RUNS / "configs" / f"{run_id}.json").write_text(json.dumps(cfg, indent=2, default=str))
    pred_path = RUNS / "preds" / f"{run_id}.csv"
    pd.DataFrame({"row": test, "y_true": y_raw[test], "y_pred": pred}).to_csv(pred_path, index=False)

    row = {
        "run_id": run_id,
        "model": f"{cfg['model']['name']}({backend})",
        "features": feature_tag(cfg),
        "split_mode": cfg["split"]["axis"],
        "seed": cfg["seed"],
        "n_train": sinfo["n_train"],
        "n_test": sinfo["n_test"],
        "metric_name": "spearman",
        "metric_value": scores.get("spearman"),
        "wall_s": wall,
        "pred_path": str(pred_path),
        "notes": json.dumps({k: v for k, v in sinfo.items() if k not in ("n_train", "n_test")}),
        "hypotheses": cfg.get("_hypotheses", ""),
        "config_hash": chash,
        "git_commit": sha,
        "dirty": dirty,
        "spearman": scores.get("spearman"),
        "pearson": scores.get("pearson"),
        "rmse": scores.get("rmse"),
        "replicate_ceiling": (repl_ceiling or {}).get("rho"),
        "y_transform": cfg["data"]["y_transform"],
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "holdout_protein": sinfo.get("holdout_protein", ""),
        "y_clip": json.dumps(cfg["data"].get("y_clip")),
        "n_features": len(names),
    }

    _mlflow_close(mlf, scores=scores, extra={"n_features": len(names), "wall_s": wall},
                  artifact=pred_path)

    print(f"  {run_id:52s} n_tr={sinfo['n_train']:6d} n_te={sinfo['n_test']:5d} "
          f"nfeat={len(names):5d} " + "  ".join(f"{k}={v}" for k, v in scores.items()) + f"  [{wall}s]")
    if "WARNING" in sinfo:
        print(f"    ! {sinfo['WARNING']}")
    return row


def append_rows(rows: list[dict]) -> None:
    RUNS.mkdir(exist_ok=True)
    exists = LOG.exists() and LOG.stat().st_size > 0
    old_header = None
    if exists:
        with LOG.open(newline="", encoding="utf-8") as fh:
            old_header = next(csv.reader(fh), None)
    if old_header and old_header != HEADER:
        # the repo shipped a 12-column header; widen it once, preserving existing rows
        old = list(csv.DictReader(LOG.open(newline="", encoding="utf-8")))
        with LOG.open("w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=HEADER)
            w.writeheader()
            for r in old:
                w.writerow({k: r.get(k, "") for k in HEADER})
        exists = True
    with LOG.open("a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=HEADER)
        if not exists:
            w.writeheader()
        for r in rows:
            w.writerow(r)
    print(f"\nappended {len(rows)} row(s) to {LOG}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=None, help="override data.interactions")
    ap.add_argument("--holdout-protein", default=None, choices=["PP7", "MS2", "Qb"],
                    help="for axis=unseen_protein/unseen_both: which protein to hold out")
    ap.add_argument("--hyp", default="", help="comma-separated hypothesis ids, e.g. H05,H09")
    ap.add_argument("--allow-proposed", action="store_true",
                    help="run hypotheses still at status 'proposed' (exploratory; normally a human "
                         "promotes them to 'validated' first)")
    ap.add_argument("--axis", default="random", help="split axis, or 'all'")
    ap.add_argument("--seeds", default="0", help="comma-separated seeds")
    ap.add_argument("--set", action="append", default=[], metavar="dotted.key=value",
                    help="config override, repeatable")
    ap.add_argument("--profile-only", action="store_true", help="print the data dossier and stop")
    ap.add_argument("--no-mlflow", action="store_true")
    args = ap.parse_args()

    overrides: dict[str, Any] = {}
    for item in args.set:
        k, _, v = item.partition("=")
        try:
            v2 = json.loads(v)
        except json.JSONDecodeError:
            v2 = v
        overrides[k] = v2
    if args.data:
        overrides["data.interactions"] = args.data
    if args.holdout_protein:
        overrides["split.holdout_protein"] = args.holdout_protein

    hyp_ids = [h.strip() for h in args.hyp.split(",") if h.strip()]
    patches = load_hypotheses(hyp_ids, allow_proposed=args.allow_proposed)
    base = cfgmod.build(patches, overrides)

    df = datamod.load(base)
    info = datamod.profile(df, base)
    datamod.print_profile(info)
    print("\n--- leakage report (aptamer side) ---")
    for k, v in splitmod.leakage_report(df, base).items():
        print(f"  {k:32s} {v}")
    ceiling = metmod.replicate_ceiling(df, base)
    if ceiling is not None:
        print(f"\n  *** replicate ceiling: spearman {ceiling['rho']} "
              f"95% CI [{ceiling['ci_lo']}, {ceiling['ci_hi']}] from {ceiling['n_groups']} groups.")
        print(f"      a PERFECT model scores at most ~{ceiling['attenuated_bound']} against one "
              f"noisy measurement; {ceiling['binder_call_disagreements']}/{ceiling['n_pairs']} "
              "repeat pairs disagree on the binder call at 3.5 ***")
    if args.profile_only:
        return

    axes = list(splitmod.AXES) if args.axis == "all" else [a.strip() for a in args.axis.split(",")]
    seeds = [int(s) for s in args.seeds.split(",")]
    rows = []
    print("\n--- runs ---")
    for axis in axes:
        for seed in seeds:
            cfg = cfgmod.apply_patch(base, {"split.axis": axis, "seed": seed})
            cfg["_hypotheses"] = "+".join(hyp_ids)
            try:
                rows.append(one_run(cfg, df, ceiling, not args.no_mlflow))
            except Exception as exc:
                print(f"  FAILED {axis} seed={seed}: {type(exc).__name__}: {exc}")
    if rows:
        append_rows(rows)
        print_table(pd.DataFrame(rows))


def print_table(tab: pd.DataFrame) -> None:
    print("\n--- ablation table (mean +/- sd over seeds) ---")
    g = tab.groupby(["split_mode", "model", "features"])
    out = g[["spearman", "pearson", "rmse"]].agg(["mean", "std", "count"]).round(4)
    print(out.to_string())
    if tab["spearman"].notna().any():
        worst = g["spearman"].std().max()
        if worst is not None and worst > 0.05:
            print(f"\n  ! seed-to-seed sd up to {worst:.3f} on spearman -- a single seed cannot "
                  "support a claim on this axis. Raise --seeds before believing any delta.")


if __name__ == "__main__":
    main()
