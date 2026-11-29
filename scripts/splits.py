#!/usr/bin/env python
"""
Leakage-aware train/test splits for an RNA variant library, plus a demonstration of
how much a random split inflates your score.

Build this on hour 1 of the hackathon, before any modelling, and report BOTH the official
metric and the held-out-by-distance metric on every slide. See docs/03-strategy.md.

Three split modes
-----------------
  random     : the naive baseline. Near-neighbours land on both sides -> optimistic.
  distance   : every test sequence is at least --min-dist mutations from EVERY train sequence.
               This is the honest answer to "does it generalise off the training manifold?"
  cluster    : greedy single-linkage clustering at --cluster-dist, then whole clusters are
               assigned to train or test. Cheaper than `distance` on large libraries and the
               standard protocol in the DMS/aptamer literature.

Usage
-----
    python scripts/splits.py --data data/raw/synthetic_library.csv
    python scripts/splits.py --data data/raw/synthetic_library.csv --mode cluster --cluster-dist 8
    python scripts/splits.py --data data/raw/synthetic_library.csv --demo    # fit CatBoost on all 3
"""
from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path

import numpy as np


def load(path: Path, seq_col: str, y_col: str) -> tuple[list[str], np.ndarray]:
    seqs: list[str] = []
    ys: list[float] = []
    with path.open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            seqs.append(row[seq_col].strip().upper().replace("T", "U"))
            ys.append(float(row[y_col]))
    return seqs, np.asarray(ys, dtype=np.float32)


def min_dist_to_set(query: list[str], reference: list[str], chunk: int = 512) -> np.ndarray:
    """Minimum Hamming distance from each query sequence to the reference set."""
    Q = np.array([list(s.encode()) for s in query], dtype=np.uint8)
    R = np.array([list(s.encode()) for s in reference], dtype=np.uint8)
    out = np.full(len(query), 10**6, dtype=np.int32)
    for start in range(0, len(R), chunk):
        block = R[start : start + chunk]
        d = (Q[:, None, :] != block[None, :, :]).sum(axis=2)
        out = np.minimum(out, d.min(axis=1))
    return out


def split_random(n: int, test_frac: float, rng: random.Random) -> tuple[np.ndarray, np.ndarray]:
    idx = list(range(n))
    rng.shuffle(idx)
    cut = int(n * (1 - test_frac))
    return np.array(idx[:cut]), np.array(idx[cut:])


def split_cluster(
    seqs: list[str], test_frac: float, cluster_dist: int, rng: random.Random
) -> tuple[np.ndarray, np.ndarray]:
    """
    Greedy single-linkage-ish clustering: walk sequences in random order, assign each to the
    first existing cluster whose representative is within cluster_dist, else start a new one.
    Then fill the test set with whole clusters until test_frac is reached.
    """
    order = list(range(len(seqs)))
    rng.shuffle(order)
    reps: list[int] = []
    members: list[list[int]] = []
    rep_arr = np.empty((0, len(seqs[0])), dtype=np.uint8)

    for i in order:
        q = np.array(list(seqs[i].encode()), dtype=np.uint8)
        if len(reps):
            d = (rep_arr != q[None, :]).sum(axis=1)
            j = int(d.argmin())
            if d[j] <= cluster_dist:
                members[j].append(i)
                continue
        reps.append(i)
        members.append([i])
        rep_arr = np.vstack([rep_arr, q[None, :]])

    cl_order = list(range(len(members)))
    rng.shuffle(cl_order)
    target = int(len(seqs) * test_frac)
    test: list[int] = []
    for c in cl_order:
        if len(test) >= target:
            break
        test.extend(members[c])
    test_set = set(test)
    train = [i for i in range(len(seqs)) if i not in test_set]
    print(f"  clustered {len(seqs)} sequences into {len(members)} clusters at d<={cluster_dist}")
    return np.array(train), np.array(test)


def split_distance(
    seqs: list[str], test_frac: float, min_dist: int, rng: random.Random
) -> tuple[np.ndarray, np.ndarray]:
    """
    Provisional random split, then move any test sequence closer than min_dist to the train set
    into train. The test set shrinks; that is the point.
    """
    train, test = split_random(len(seqs), test_frac, rng)
    train_seqs = [seqs[i] for i in train]
    d = min_dist_to_set([seqs[i] for i in test], train_seqs)
    keep = test[d >= min_dist]
    moved = test[d < min_dist]
    train = np.concatenate([train, moved])
    print(f"  kept {len(keep)}/{len(test)} test sequences at min Hamming distance >= {min_dist}")
    if len(keep) < 50:
        print("  ! test set is tiny -- lower --min-dist or use --mode cluster")
    return train, keep


def kmer_features(seqs: list[str], k: int = 4) -> np.ndarray:
    """Simple k-mer count featuriser -- the M0 baseline from docs/03-strategy.md."""
    from itertools import product

    kmers = {"".join(p): i for i, p in enumerate(product("ACGU", repeat=k))}
    X = np.zeros((len(seqs), len(kmers)), dtype=np.float32)
    for r, s in enumerate(seqs):
        for i in range(len(s) - k + 1):
            j = kmers.get(s[i : i + k])
            if j is not None:
                X[r, j] += 1
    return X


def demo(seqs: list[str], y: np.ndarray, args: argparse.Namespace) -> None:
    """Fit the same M0 model under all three splits and print the inflation."""
    try:
        from catboost import CatBoostRegressor

        def fit_predict(Xtr, ytr, Xte):
            m = CatBoostRegressor(iterations=400, depth=6, verbose=0, random_seed=args.seed)
            m.fit(Xtr, ytr)
            return m.predict(Xte)

        backend = "catboost"
    except ImportError:
        try:
            from sklearn.ensemble import HistGradientBoostingRegressor

            def fit_predict(Xtr, ytr, Xte):
                m = HistGradientBoostingRegressor(max_iter=400, random_state=args.seed)
                m.fit(Xtr, ytr)
                return m.predict(Xte)

            backend = "sklearn HistGradientBoosting (catboost not installed)"
        except ImportError:
            # numpy-only ridge: weaker, but it still demonstrates the leakage gap, and it means
            # this script has zero dependencies beyond numpy.
            def fit_predict(Xtr, ytr, Xte):
                Xtr1 = np.hstack([Xtr, np.ones((len(Xtr), 1), dtype=np.float32)])
                Xte1 = np.hstack([Xte, np.ones((len(Xte), 1), dtype=np.float32)])
                lam = 1.0
                A = Xtr1.T @ Xtr1 + lam * np.eye(Xtr1.shape[1], dtype=np.float32)
                w = np.linalg.solve(A, Xtr1.T @ ytr)
                return Xte1 @ w

            backend = "numpy ridge (neither catboost nor sklearn available)"

    def spearman(a: np.ndarray, b: np.ndarray) -> float:
        ra = np.argsort(np.argsort(a)).astype(np.float64)
        rb = np.argsort(np.argsort(b)).astype(np.float64)
        ra -= ra.mean()
        rb -= rb.mean()
        denom = np.sqrt((ra**2).sum() * (rb**2).sum())
        return float((ra * rb).sum() / denom) if denom else float("nan")

    print(f"backend: {backend}")
    X = kmer_features(seqs, args.k)
    rng = random.Random(args.seed)
    results = {}
    for mode in ("random", "cluster", "distance"):
        print(f"\n[{mode}]")
        r = random.Random(args.seed)
        if mode == "random":
            tr, te = split_random(len(seqs), args.test_frac, r)
        elif mode == "cluster":
            tr, te = split_cluster(seqs, args.test_frac, args.cluster_dist, r)
        else:
            tr, te = split_distance(seqs, args.test_frac, args.min_dist, r)
        if len(te) < 20:
            print("  skipped: test set too small")
            continue
        pred = fit_predict(X[tr], y[tr], X[te])
        rho = spearman(pred, y[te])
        results[mode] = rho
        print(f"  n_train={len(tr)}  n_test={len(te)}  Spearman={rho:.4f}")

    if "random" in results and len(results) > 1:
        print("\n--- inflation from using a random split ---")
        for mode, rho in results.items():
            if mode != "random":
                print(f"  random ({results['random']:.4f}) vs {mode} ({rho:.4f}): "
                      f"+{results['random'] - rho:.4f} Spearman of pure leakage")
        print("\nThis table, on the real data, is a presentable scientific finding. Make the plot.")
    _ = rng


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--seq-col", default="rna_seq")
    ap.add_argument("--y-col", default="score")
    ap.add_argument("--mode", choices=["random", "cluster", "distance"], default="cluster")
    ap.add_argument("--test-frac", type=float, default=0.2)
    ap.add_argument("--min-dist", type=int, default=10, help="for --mode distance")
    ap.add_argument("--cluster-dist", type=int, default=8, help="for --mode cluster")
    ap.add_argument("--k", type=int, default=4, help="k for the k-mer demo featuriser")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--demo", action="store_true", help="fit CatBoost under all three splits")
    ap.add_argument("--out-prefix", type=Path, default=None, help="write {prefix}_train.csv/_test.csv")
    args = ap.parse_args()

    seqs, y = load(args.data, args.seq_col, args.y_col)
    lengths = {len(s) for s in seqs}
    print(f"loaded {len(seqs)} sequences, lengths={sorted(lengths)[:5]}"
          f"{' ...' if len(lengths) > 5 else ''}, y mean={y.mean():.3f}")
    if len(lengths) > 1:
        print("! sequences are not all the same length -- Hamming distance needs equal lengths.")
        print("  Use edit distance (e.g. rapidfuzz) or MMseqs2 clustering instead.")
        return

    if args.demo:
        demo(seqs, y, args)
        return

    rng = random.Random(args.seed)
    if args.mode == "random":
        tr, te = split_random(len(seqs), args.test_frac, rng)
    elif args.mode == "cluster":
        tr, te = split_cluster(seqs, args.test_frac, args.cluster_dist, rng)
    else:
        tr, te = split_distance(seqs, args.test_frac, args.min_dist, rng)
    print(f"train={len(tr)}  test={len(te)}")

    if args.out_prefix:
        args.out_prefix.parent.mkdir(parents=True, exist_ok=True)
        for name, idx in (("train", tr), ("test", te)):
            p = Path(f"{args.out_prefix}_{name}.csv")
            with p.open("w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh)
                w.writerow([args.seq_col, args.y_col])
                for i in idx:
                    w.writerow([seqs[i], float(y[i])])
            print(f"wrote {p}")


if __name__ == "__main__":
    main()
