"""The generalization axes. This module is the scientific core, not plumbing.

"No splits are provided. Choosing them is part of the problem." -- judging criteria.
"Split by `aptamer_id`, by sequence cluster, by `design_class`, or by distance from the
wild type, and say which." -- sources/data_set/README.md

So there are five real axes here plus the flattering one:

  random            naive row split. 97% of rows share their aptamer with another row, so this
                    leaks by construction. Kept as the control that shows how much.
  unseen_aptamer    whole aptamer sequence CLUSTERS held out. Lengths run 14-27 nt so the
                    clustering is 3-mer cosine, not Hamming.
  unseen_design     whole design_class values held out. The README calls design_class "a strong
                    feature and a strong leak": variants within a class are near-identical.
  unseen_wt_shell   train on the inner shell (close to the wild type it was designed from),
                    test on the outer shell. The extrapolation a designer actually needs.
                    Only 18% of rows sit within 4 mutations of any wild type.
  unseen_protein    LEAVE ONE PROTEIN OUT, by name. There are THREE proteins, so this is three
                    named transfers, not a sampled axis. MS2 and Qb are homologous; PP7 is from
                    another phage and is the hard direction.
  unseen_both       held-out aptamer clusters x the held-out protein. Hardest.
"""
from __future__ import annotations

from collections import Counter

import numpy as np

AXES = ("random", "unseen_aptamer", "unseen_design", "unseen_wt_shell",
        "unseen_protein", "unseen_both")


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


def aptamer_clusters(df, cfg) -> np.ndarray:
    """Cluster label per ROW for the aptamer side, cached on the frame."""
    d, s = cfg["data"], cfg["split"]
    key = "_apt_cluster"
    if key in df.columns:
        return df[key].to_numpy()
    apt_u = sorted(df[d["aptamer_col"]].unique())
    lab = cluster_cosine(apt_u, s.get("aptamer_cluster_sim", 0.9), seed=cfg["seed"])
    df[key] = df[d["aptamer_col"]].map(dict(zip(apt_u, lab))).to_numpy()
    return df[key].to_numpy()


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
    s, d = cfg["split"], cfg["data"]
    axis = s["axis"]
    if axis not in AXES:
        raise ValueError(f"unknown split axis {axis!r}; expected one of {AXES}")
    rng = np.random.default_rng(cfg["seed"] if seed is None else seed)
    n = len(df)
    info: dict = {"axis": axis}

    if axis == "random":
        idx = rng.permutation(n)
        cut = int(n * (1 - s["test_frac"]))
        train, test = idx[:cut], idx[cut:]
        info["WARNING"] = ("random split over rows: 97% of rows share their aptamer with "
                           "another row, so this number is inflated by construction")

    elif axis == "unseen_aptamer":
        g = aptamer_clusters(df, cfg)
        info["n_aptamer_clusters"] = int(len(np.unique(g)))
        held = _holdout_groups(g, s["test_frac"], rng)
        mask = np.isin(g, list(held))
        train, test = np.flatnonzero(~mask), np.flatnonzero(mask)

    elif axis == "unseen_design":
        g = df["design_class"].to_numpy()
        info["n_design_classes"] = int(len(np.unique(g)))
        held = _holdout_groups(g, s["test_frac"], rng)
        mask = np.isin(g, list(held))
        train, test = np.flatnonzero(~mask), np.flatnonzero(mask)
        info["held_classes"] = ",".join(sorted(map(str, held))[:6]) + ("..." if len(held) > 6 else "")

    elif axis == "unseen_wt_shell":
        thr = s.get("wt_shell_min", 8)
        dist = df["wt_dist"].to_numpy(dtype=float)
        far = np.nan_to_num(dist, nan=-1) >= thr
        train, test = np.flatnonzero(~far & (np.nan_to_num(dist, nan=-1) >= 0)), np.flatnonzero(far)
        info["wt_shell_min"] = thr
        info["train_wt_dist_max"] = float(np.nanmax(dist[train])) if len(train) else None
        info["test_wt_dist_min"] = float(np.nanmin(dist[test])) if len(test) else None

    elif axis == "unseen_protein":
        p = str(s.get("holdout_protein", "PP7"))
        col = df[d["protein_id_col"]].to_numpy()
        if p not in set(col):
            raise ValueError(f"holdout_protein {p!r} not in data; have {sorted(set(col))}")
        mask = col == p
        train, test = np.flatnonzero(~mask), np.flatnonzero(mask)
        info["holdout_protein"] = p
        info["train_proteins"] = ",".join(sorted(set(col[~mask])))
        info["WARNING"] = (f"leave-one-protein-out over 3 proteins: this is ONE transfer "
                           f"(->{p}), not a sampled axis. No error bar exists across proteins.")

    else:  # unseen_both
        p = str(s.get("holdout_protein", "PP7"))
        g = aptamer_clusters(df, cfg)
        held_a = _holdout_groups(g, s["test_frac"], rng)
        ma = np.isin(g, list(held_a))
        mp = df[d["protein_id_col"]].to_numpy() == p
        test = np.flatnonzero(ma & mp)
        train = np.flatnonzero(~ma & ~mp)       # strict: neither entity seen in training
        info["holdout_protein"] = p

    info["n_train"], info["n_test"] = int(len(train)), int(len(test))

    # --- disjointness assertions. A split that silently leaks is worse than a crash. ------
    if axis in ("unseen_aptamer", "unseen_both"):
        g = aptamer_clusters(df, cfg)
        shared = set(g[train]) & set(g[test])
        if shared:
            raise AssertionError(f"{axis}: {len(shared)} aptamer clusters in BOTH sides")
    if axis in ("unseen_protein", "unseen_both"):
        pc = df[d["protein_id_col"]].to_numpy()
        if set(pc[train]) & set(pc[test]):
            raise AssertionError(f"{axis}: held-out protein appears in training")
    if axis == "unseen_design":
        dc = df["design_class"].to_numpy()
        if set(dc[train]) & set(dc[test]):
            raise AssertionError("unseen_design: a design_class appears on both sides")
    # the aptamer ID itself must never straddle a sequence-level split
    if axis in ("unseen_aptamer", "unseen_design", "unseen_wt_shell", "unseen_both"):
        aid = df[d["aptamer_id_col"]].to_numpy()
        n_shared = len(set(aid[train]) & set(aid[test]))
        info["shared_aptamer_ids"] = n_shared
        if axis in ("unseen_aptamer", "unseen_both") and n_shared:
            raise AssertionError(f"{axis}: {n_shared} aptamer_ids on both sides")
    return train, test, info


def leakage_report(df, cfg) -> dict:
    """How much near-duplication is there, i.e. how much does `random` overstate?"""
    d = cfg["data"]
    g = aptamer_clusters(df, cfg)
    sizes = Counter(g.tolist())
    aid = df[d["aptamer_id_col"]]
    return {
        "n_rows": len(df),
        "n_aptamer_ids": int(aid.nunique()),
        "n_aptamer_clusters": int(len(sizes)),
        "largest_cluster_rows": max(sizes.values()),
        "frac_rows_in_multi_row_cluster": round(
            float(sum(v for v in sizes.values() if v > 1) / len(df)), 4),
        "frac_rows_sharing_aptamer_id": round(
            float(aid.duplicated(keep=False).mean()), 4),
        "n_design_classes": int(df["design_class"].nunique()),
    }
