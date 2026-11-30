"""Base config, dotted-key patching, and run identity.

The whole hypothesis mechanism rests on one rule: a hypothesis is a *patch on this dict*,
never a code branch. Then combinations, replays and ablations are free.
"""
from __future__ import annotations

import copy
import hashlib
import json
from typing import Any

BASE: dict[str, Any] = {
    "data": {
        "path": "data/raw/synthetic_pairs.csv",
        "aptamer_col": "aptamer_seq",
        "protein_col": "protein_seq",
        "aptamer_id_col": "aptamer_id",
        "protein_id_col": "protein_id",
        "y_col": "brightness",
        "drop_prefix": "true_",          # ground-truth columns must never reach a model
        "dedupe": True,
        "drop_censored": False,          # keep them; censoring is modelled, not deleted
        "y_transform": "none",           # none | rank | logit
        "shuffle_labels": False,         # NEGATIVE CONTROL: must score ~0. Run it after every
                                         # change to the split or feature code, or you will not
                                         # notice the day you leak the label into a feature.
    },
    "features": {
        "rna_kmer": True,
        "rna_kmer_k": [3, 4],
        "rna_physchem": True,
        "rna_structure": False,          # ViennaRNA; the M2 ablation switches this on
        "protein_physchem": True,
        "protein_kmer": False,
        "protein_kmer_k": [2],
        "plate_features": False,         # plate/well: a known artifact. Off by default, ablate on.
        "rna_embedding": None,           # e.g. "multimolecule/rnafm"
        "protein_embedding": None,       # e.g. "facebook/esm2_t12_35M_UR50D"
    },
    "model": {
        "name": "gbdt",                  # gbdt | ridge | mean
        "iterations": 600,
        "depth": 6,
        "lr": 0.05,
    },
    "loss": {"name": "l2"},              # l2 | ranking | censored
    "split": {
        "axis": "random",                # random | unseen_aptamer | unseen_protein | unseen_both
        "test_frac": 0.2,
        "aptamer_cluster_dist": 8,       # Hamming, for SELEX-like near-duplicates
        "protein_cluster_sim": 0.9,      # 3-mer cosine
        "val_frac": 0.0,
    },
    "eval": {"metrics": ["spearman", "pearson", "rmse"], "bootstrap": 1000},
    "seed": 0,
}


def set_dotted(cfg: dict, key: str, value: Any) -> None:
    node = cfg
    parts = key.split(".")
    for p in parts[:-1]:
        if p not in node or not isinstance(node[p], dict):
            node[p] = {}
        node = node[p]
    node[parts[-1]] = value


def get_dotted(cfg: dict, key: str, default: Any = None) -> Any:
    node: Any = cfg
    for p in key.split("."):
        if not isinstance(node, dict) or p not in node:
            return default
        node = node[p]
    return node


def apply_patch(cfg: dict, patch: dict[str, Any]) -> dict:
    """Apply a flat {dotted.key: value} patch to a copy of cfg."""
    out = copy.deepcopy(cfg)
    for k, v in (patch or {}).items():
        set_dotted(out, k, v)
    return out


def build(patches: list[dict[str, Any]] | None = None, overrides: dict[str, Any] | None = None) -> dict:
    cfg = copy.deepcopy(BASE)
    for p in patches or []:
        cfg = apply_patch(cfg, p)
    if overrides:
        cfg = apply_patch(cfg, overrides)
    return cfg


#: keys excluded from the recipe hash: a recipe is "what was tried", not "how it was sampled".
#: Seeds and the split axis are logged as their own columns, so the same recipe keeps one hash
#: across seeds and axes. That is what makes `groupby(recipe_hash)` an ablation table.
VOLATILE = ("seed", "_hypotheses", "split.axis")


def config_hash(cfg: dict, length: int = 10, volatile: tuple[str, ...] = VOLATILE) -> str:
    c = copy.deepcopy(cfg)
    for key in volatile:
        parts = key.split(".")
        node = c
        for p in parts[:-1]:
            node = node.get(p, {}) if isinstance(node, dict) else {}
        if isinstance(node, dict):
            node.pop(parts[-1], None)
    blob = json.dumps(c, sort_keys=True, default=str).encode()
    return hashlib.sha256(blob).hexdigest()[:length]
