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
        # Katz et al. 2021 as redistributed by A51. sources/data_set/README.md is the truth;
        # anything in docs/ predating 2026-12-01 was written from the teaser page and is a guess.
        "interactions": "sources/data_set/interactions.csv",
        "rbps": "sources/data_set/RBPs.csv",
        "aptamer_col": "aptamer_rna",
        "protein_col": "aa_seq",          # joined in from RBPs.csv
        "aptamer_id_col": "aptamer_id",   # 9,851 ids for 9,850 sequences -- key on the ID
        "protein_id_col": "rbp",          # PP7 | MS2 | Qb. THREE. See the warning in profile().
        "y_col": "rscore",
        # rscore is unbounded below (-249 to +43, median -0.86): a very negative value means the
        # reporter went UP with induction, which is not "weak binding", it is a different event.
        # The dataset README itself clips to [-20, 50] before quoting the replicate agreement,
        # and clipping lifts the within-group sd from 4.38 to 3.41, matching their 3.36.
        "y_clip": [-20.0, 50.0],
        "replicates": "aggregate",        # aggregate (median) | first | keep
        "y_transform": "none",            # none | rank | logit
        "shuffle_labels": False,          # NEGATIVE CONTROL: must score ~0.
        # Columns that must never reach a model. `ddg` was already removed upstream because it
        # was an affine function of the label; these are the ones still in the file.
        "drop_cols": ["rscore", "replicate_group", "variant_id", "prefix", "position"],
    },
    "features": {
        "rna_kmer": True,
        "rna_kmer_k": [3, 4],
        "rna_physchem": True,
        "rna_structure": False,           # recompute folds with ViennaRNA (the file ships them)
        "given_structure": True,          # use the SHIPPED structure/mfe/site_length columns
        "hairpin_anatomy": True,          # stem/bulge/loop parse -- see arny/anatomy.py
        "edit_distances": True,           # edit_dist_pp7/ms2/qb, shipped
        "design_class": False,            # STRONG feature and STRONG leak. See note below.
        # NOT a batch covariate, despite looking like one: `suffix` is a READING-FRAME PAD.
        # len(prefix) + site_length + len(suffix) is divisible by 3 in 25062 of 25063 rows, so
        # the mCherry ORF stays in frame. It is a deterministic function of site_length % 3 and
        # carries no independent information. Left on only so the redundancy is ablatable.
        "suffix": False,
        "protein_onehot": True,           # with 3 proteins this is the honest encoding
        "protein_physchem": False,        # 3 distinct rows: it memorises, it does not generalise
        "protein_kmer": False,
        "protein_kmer_k": [2],
        "rna_embedding": None,            # e.g. "multimolecule/rnafm"
        "protein_embedding": None,
    },
    "model": {
        "name": "gbdt",                   # gbdt | ridge | mean
        "iterations": 600,
        "depth": 6,
        "lr": 0.05,
    },
    "loss": {"name": "l2"},
    "split": {
        # "Split by aptamer_id, by sequence cluster, by design_class, or by distance from the
        # wild type, and say which." -- sources/data_set/README.md
        "axis": "random",
        "test_frac": 0.2,
        "holdout_protein": "PP7",         # for axis=unseen_protein. PP7 is the hard direction:
                                          # MS2 and Qb are homologous, PP7 is from another phage.
        "wt_shell_min": 8,                # for axis=unseen_wt_shell: test = dist >= this
        "aptamer_cluster_sim": 0.9,       # 3-mer cosine; lengths vary 14-27 so Hamming cannot
        "aptamer_cluster_dist": 8,        # used only when all lengths are equal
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
