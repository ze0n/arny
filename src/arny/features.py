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


def _cached(name: str, seqs: list[str], builder, params: object = None) -> pd.DataFrame:
    """Cache a feature block per (sequence set, BUILDER PARAMETERS).

    `params` is not optional in spirit. Keying on the sequences alone makes two different
    feature definitions collide: rna_kmer with k=[3,4] and k=[3,4,5,6] hash identically, so the
    second silently reads the first's parquet and the 5-/6-mers are never computed. That is a
    silent wrong answer -- the run completes, logs a plausible number, and reports NO effect.
    Found 2026-11-30: H07 (longer k-mers) came back identical to the baseline to three decimals
    on all four axes, which is what tipped it off.
    """
    CACHE.mkdir(parents=True, exist_ok=True)
    import hashlib

    blob = "|".join(sorted(seqs)) + "||params=" + repr(params)
    key = hashlib.sha256(blob.encode()).hexdigest()[:12]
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
    n = len(df)

    def add(frame: pd.DataFrame) -> None:
        blocks.append(frame.reset_index(drop=True))

    if f.get("rna_kmer"):
        t = _cached("rna_kmer", apt_u, lambda s: _kmer_table(s, f["rna_kmer_k"], "ACGU", "rna"),
                    params=("k", tuple(f["rna_kmer_k"])))
        add(t.reindex(apt))
    if f.get("rna_physchem") or f.get("rna_structure"):
        nm = "rna_pc_struct" if f.get("rna_structure") else "rna_pc"
        t = _cached(nm, apt_u, lambda s: _physchem_table(s, "rna", bool(f.get("rna_structure"))),
                    params=("struct", bool(f.get("rna_structure"))))
        add(t.reindex(apt))

    # --- blocks that read what the dataset already ships ------------------------------
    if f.get("given_structure"):
        add(pd.DataFrame({
            "giv_mfe": df["mfe"].to_numpy(np.float32),
            "giv_site_length": df["site_length"].to_numpy(np.float32),
            "giv_mfe_per_nt": (df["mfe"] / df["site_length"]).to_numpy(np.float32),
            "giv_unfolded": (df["mfe"] >= -0.01).to_numpy(np.float32),
        }))
    if f.get("hairpin_anatomy"):
        from . import anatomy

        pairs = sorted(set(zip(df[d["aptamer_col"]], df["structure"])))
        tab = _cached("anatomy", [f"{s}|{ss}" for s, ss in pairs],
                      lambda _keys: anatomy.table(pairs), params=("v2",))
        key = df[d["aptamer_col"]].astype(str) + "|" + df["structure"].astype(str)
        add(tab.reindex(key.tolist()))
    if f.get("edit_distances"):
        e = df[["edit_dist_pp7", "edit_dist_ms2", "edit_dist_qb"]].astype(np.float32)
        e = e.rename(columns=lambda c: "ed_" + c.replace("edit_dist_", ""))
        e["ed_query"] = df["query_wt_dist"].to_numpy(np.float32)
        e["ed_min"] = df["min_wt_dist"].to_numpy(np.float32)
        e["ed_is_cognate"] = df["is_cognate"].to_numpy(np.float32)
        add(e)
    if f.get("suffix"):
        s = df["suffix"].fillna("").astype(str)
        add(pd.DataFrame({f"sfx_{v or 'none'}": (s == v).to_numpy(np.float32)
                          for v in ("", "T", "CT")}))
    if f.get("design_class"):
        # The README: "design_class is a strong feature and a strong leak." Honest only on a
        # split that holds whole classes out, so say so loudly rather than quietly winning.
        if cfg["split"]["axis"] not in ("unseen_design", "unseen_wt_shell"):
            print("  ! design_class features ON with split.axis="
                  f"{cfg['split']['axis']} -- variants in a class are near-identical, so this "
                  "number is not a generalisation claim. Use axis=unseen_design.")
        dc = pd.get_dummies(df["design_class"].astype(str), prefix="dc", dtype=np.float32)
        add(dc)

    # --- protein side. THREE proteins: one-hot is the honest encoding. -----------------
    if f.get("protein_onehot"):
        add(pd.get_dummies(df[d["protein_id_col"]].astype(str), prefix="prot", dtype=np.float32))
    if f.get("protein_physchem"):
        t = _cached("prot_pc", prot_u, lambda s: _physchem_table(s, "protein", False), params=("pc",))
        add(t.reindex(prot))
    if f.get("protein_kmer"):
        aa = "ACDEFGHIKLMNPQRSTVWY"
        t = _cached("prot_kmer", prot_u, lambda s: _kmer_table(s, f["protein_kmer_k"], aa, "prot"),
                    params=("k", tuple(f["protein_kmer_k"])))
        add(t.reindex(prot))

    if f.get("rna_embedding") or f.get("protein_embedding"):
        from . import embeddings

        if f.get("rna_embedding"):
            add(embeddings.table(apt_u, f["rna_embedding"], "rna").reindex(apt))
        if f.get("protein_embedding"):
            add(embeddings.table(prot_u, f["protein_embedding"], "prot").reindex(prot))

    if not blocks:
        raise ValueError("no feature blocks enabled")
    for b in blocks:
        if len(b) != n:
            raise AssertionError(f"feature block has {len(b)} rows, expected {n}")
    X = pd.concat(blocks, axis=1)

    # --- leak guard: assert no forbidden column reached the matrix ---------------------
    forbidden = set(df.attrs.get("forbidden_cols", [])) | {d["y_col"], "_y", "_y_clipped"}
    hit = forbidden & set(X.columns)
    if hit:
        raise AssertionError(f"LABEL LEAK: forbidden columns in the feature matrix: {sorted(hit)}")

    X = X.replace([np.inf, -np.inf], np.nan).fillna(0.0)
    X = X.loc[:, X.std(axis=0) > 0]        # constant columns carry no information
    return X.to_numpy(dtype=np.float32), list(X.columns)
