"""The four generalization axes, cluster-aware.

"No splits are provided -- choosing them is part of the problem", and `generalization` is a
judging criterion. So this module is the scientific core, not plumbing.

  random          naive row split. Both entities seen, new combination, near-duplicates leak.
  unseen_aptamer  whole aptamer CLUSTERS held out (SELEX gives near-duplicates: clustering is
                  mandatory, or the axis is a lie).
  unseen_protein  whole protein clusters held out. The axis A51 actually cares about.
  unseen_both     test = held-out aptamer clusters x held-out protein clusters. Hardest.
"""
from __future__ import annotations

from collections import Counter

import numpy as np

AXES = ("random", "unseen_aptamer", "unseen_protein", "unseen_both")


# ------------------------------------------------------------------ clustering

def _kmer_matrix(seqs: list[str], k: int) -> np.ndarray:
    vocab: dict[str, int] = {}
    rows = []
    for s in seqs:
        c = Counter(s[i : i + k] for i in range(len(s) - k + 1))
        for key in c:
            vocab.setdefault(key, len(vocab))
        rows.append(c)
    X = np.zeros((len(seqs), len(vocab)), dtype=np.float32)
    for r, c in enumerate(rows):
        for key, v in c.items():
            X[r, vocab[key]] = v
    n = np.linalg.norm(X, axis=1, keepdims=True)
    return X / np.maximum(n, 1e-9)


def cluster_cosine(seqs: list[str], sim: float = 0.9, k: int = 3, seed: int = 0) -> np.ndarray:
    """Greedy leader clustering on k-mer cosine similarity. Length-agnostic."""
    X = _kmer_matrix(seqs, k)
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(seqs))
    labels = np.full(len(seqs), -1, dtype=np.int64)
    reps: list[int] = []
    for i in order:
        if reps:
            s = X[reps] @ X[i]
            j = int(np.argmax(s))
            if s[j] >= sim:
                labels[i] = labels[reps[j]]
                continue
        labels[i] = len(reps)
        reps.append(int(i))
    return labels


def cluster_hamming(seqs: list[str], max_dist: int = 8, seed: int = 0) -> np.ndarray:
    """Greedy leader clustering on Hamming distance. Requires equal lengths."""
    lengths = {len(s) for s in seqs}
    if len(lengths) != 1:
        return cluster_cosine(seqs, sim=0.9, seed=seed)
    A = np.frombuffer("".join(seqs).encode(), dtype=np.uint8).reshape(len(seqs), -1)
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(seqs))
    labels = np.full(len(seqs), -1, dtype=np.int64)
    reps: list[int] = []
    for i in order:
        if reps:
            d = (A[reps] != A[i]).sum(axis=1)
            j = int(np.argmin(d))
            if d[j] <= max_dist:
                labels[i] = labels[reps[j]]
                continue
        labels[i] = len(reps)
        reps.append(int(i))
    return labels


def entity_clusters(df, cfg) -> tuple[np.ndarray, np.ndarray]:
    """Cluster labels per ROW for the aptamer side and the protein side."""
    d, s = cfg["data"], cfg["split"]
    apt_u = sorted(df[d["aptamer_col"]].unique())
    prot_u = sorted(df[d["protein_col"]].unique())
    apt_lab = cluster_hamming(apt_u, s["aptamer_cluster_dist"], seed=cfg["seed"])
    prot_lab = cluster_cosine(prot_u, s["protein_cluster_sim"], seed=cfg["seed"])
    amap = dict(zip(apt_u, apt_lab))
    pmap = dict(zip(prot_u, prot_lab))
    return (
        df[d["aptamer_col"]].map(amap).to_numpy(),
        df[d["protein_col"]].map(pmap).to_numpy(),
    )


# ------------------------------------------------------------------ splits

def _holdout_groups(groups: np.ndarray, frac: float, rng: np.random.Generator) -> set:
    uniq = np.unique(groups)
    rng.shuffle(uniq)
    sizes = {g: int((groups == g).sum()) for g in uniq}
    target = frac * len(groups)
    held: set = set()
    acc = 0
    for g in uniq:
        if acc >= target:
            break
        held.add(g)
        acc += sizes[g]
    return held


def make_split(df, cfg, seed: int | None = None) -> tuple[np.ndarray, np.ndarray, dict]:
    """Return (train_idx, test_idx, info) for cfg['split']['axis']."""
    s = cfg["split"]
    axis = s["axis"]
    if axis not in AXES:
        raise ValueError(f"unknown split axis {axis!r}; expected one of {AXES}")
    rng = np.random.default_rng(cfg["seed"] if seed is None else seed)
    n = len(df)
    apt_g, prot_g = entity_clusters(df, cfg)
    info = {
        "axis": axis,
        "n_aptamer_clusters": int(len(np.unique(apt_g))),
        "n_protein_clusters": int(len(np.unique(prot_g))),
    }

    if axis == "random":
        idx = rng.permutation(n)
        cut = int(n * (1 - s["test_frac"]))
        train, test = idx[:cut], idx[cut:]
    elif axis == "unseen_aptamer":
        held = _holdout_groups(apt_g, s["test_frac"], rng)
        mask = np.isin(apt_g, list(held))
        train, test = np.flatnonzero(~mask), np.flatnonzero(mask)
    elif axis == "unseen_protein":
        held = _holdout_groups(prot_g, s["test_frac"], rng)
        mask = np.isin(prot_g, list(held))
        train, test = np.flatnonzero(~mask), np.flatnonzero(mask)
    else:  # unseen_both
        f = float(np.sqrt(s["test_frac"]))
        held_a = _holdout_groups(apt_g, f, rng)
        held_p = _holdout_groups(prot_g, f, rng)
        ma, mp = np.isin(apt_g, list(held_a)), np.isin(prot_g, list(held_p))
        test = np.flatnonzero(ma & mp)
        train = np.flatnonzero(~ma & ~mp)   # strict: neither entity seen in training

    info["n_train"], info["n_test"] = int(len(train)), int(len(test))
    if len(test) < 30:
        info["WARNING"] = "test set under 30 rows -- lower the cluster threshold or the axis is unusable"
    return train, test, info


def leakage_report(df, cfg) -> dict:
    """How much near-duplication is there? Run this before trusting any split."""
    d = cfg["data"]
    apt_u = sorted(df[d["aptamer_col"]].unique())
    lab = cluster_hamming(apt_u, cfg["split"]["aptamer_cluster_dist"], seed=cfg["seed"])
    sizes = Counter(lab.tolist())
    big = sum(v for v in sizes.values() if v > 1)
    return {
        "n_unique_aptamers": len(apt_u),
        "n_aptamer_clusters": len(sizes),
        "frac_in_multi_member_clusters": round(big / max(1, len(apt_u)), 4),
        "largest_cluster": max(sizes.values()) if sizes else 0,
    }
