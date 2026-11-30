"""Feature blocks, cached per unique sequence.

Each block is switchable from the config, which is what makes feature hypotheses (M2 structure,
plate artifacts, embeddings) ablatable without touching code.
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

_SCRIPTS = Path(__file__).resolve().parents[2] / "scripts"
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

CACHE = Path("data/cache")


def _kmer_table(seqs: list[str], ks: list[int], alphabet: str, prefix: str) -> pd.DataFrame:
    from itertools import product

    cols: dict[str, np.ndarray] = {}
    for k in ks:
        kmers = ["".join(p) for p in product(alphabet, repeat=k)]
        index = {km: i for i, km in enumerate(kmers)}
        X = np.zeros((len(seqs), len(kmers)), dtype=np.float32)
        for r, s in enumerate(seqs):
            c = Counter(s[i : i + k] for i in range(len(s) - k + 1))
            denom = max(1, len(s) - k + 1)
            for km, v in c.items():
                j = index.get(km)
                if j is not None:
                    X[r, j] = v / denom
        for j, km in enumerate(kmers):
            cols[f"{prefix}_k{k}_{km}"] = X[:, j]
    return pd.DataFrame(cols, index=seqs)


def _physchem_table(seqs: list[str], kind: str, structure: bool) -> pd.DataFrame:
    import features_physchem as fp  # scripts/features_physchem.py

    rows = []
    for s in seqs:
        if kind == "protein":
            d = fp.protein_features(s)
        else:
            d = dict(fp.rna_sequence_features(s))
            if structure:
                d.update(fp.rna_structure_features(s))
        rows.append(d)
    out = pd.DataFrame(rows, index=seqs)
    out.columns = [f"{kind}_{c}" for c in out.columns]
    return out.astype(np.float32)


def _cached(name: str, seqs: list[str], builder) -> pd.DataFrame:
    CACHE.mkdir(parents=True, exist_ok=True)
    import hashlib

    key = hashlib.sha256(("|".join(sorted(seqs))).encode()).hexdigest()[:12]
    path = CACHE / f"{name}_{key}.parquet"
    if path.exists():
        return pd.read_parquet(path)
    tab = builder(seqs)
    try:
        tab.to_parquet(path)
    except Exception as exc:  # parquet optional
        print(f"  (cache write skipped: {exc})")
    return tab


def build(df: pd.DataFrame, cfg: dict[str, Any]) -> tuple[np.ndarray, list[str]]:
    d, f = cfg["data"], cfg["features"]
    apt = df[d["aptamer_col"]].tolist()
    prot = df[d["protein_col"]].tolist()
    apt_u, prot_u = sorted(set(apt)), sorted(set(prot))
    blocks: list[pd.DataFrame] = []

    if f["rna_kmer"]:
        t = _cached("rna_kmer", apt_u, lambda s: _kmer_table(s, f["rna_kmer_k"], "ACGU", "rna"))
        blocks.append(t.reindex(apt).reset_index(drop=True))
    if f["rna_physchem"] or f["rna_structure"]:
        nm = "rna_pc_struct" if f["rna_structure"] else "rna_pc"
        t = _cached(nm, apt_u, lambda s: _physchem_table(s, "rna", f["rna_structure"]))
        blocks.append(t.reindex(apt).reset_index(drop=True))
    if f["protein_physchem"]:
        t = _cached("prot_pc", prot_u, lambda s: _physchem_table(s, "protein", False))
        blocks.append(t.reindex(prot).reset_index(drop=True))
    if f["protein_kmer"]:
        aa = "ACDEFGHIKLMNPQRSTVWY"
        t = _cached("prot_kmer", prot_u, lambda s: _kmer_table(s, f["protein_kmer_k"], aa, "prot"))
        blocks.append(t.reindex(prot).reset_index(drop=True))
    if f.get("plate_features") and "plate" in df.columns:
        blocks.append(
            df[[c for c in ("plate", "well_row", "well_col") if c in df.columns]]
            .astype(np.float32)
            .reset_index(drop=True)
        )
    if f.get("rna_embedding") or f.get("protein_embedding"):
        from . import embeddings

        if f.get("rna_embedding"):
            t = embeddings.table(apt_u, f["rna_embedding"], "rna")
            blocks.append(t.reindex(apt).reset_index(drop=True))
        if f.get("protein_embedding"):
            t = embeddings.table(prot_u, f["protein_embedding"], "prot")
            blocks.append(t.reindex(prot).reset_index(drop=True))

    if not blocks:
        raise ValueError("no feature blocks enabled")
    X = pd.concat(blocks, axis=1)
    X = X.replace([np.inf, -np.inf], np.nan).fillna(0.0)
    X = X.loc[:, X.std(axis=0) > 0]        # constant columns carry no information
    return X.to_numpy(dtype=np.float32), list(X.columns)
