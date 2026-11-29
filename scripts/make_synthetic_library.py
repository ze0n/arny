#!/usr/bin/env python
"""
Generate a synthetic 80-nt RNA binding library with a KNOWN answer.

Why this exists
---------------
The highest-value prep task before InterfaceHack is not downloading weights, it is proving
that your pipeline can recover a signal you planted yourself. This script creates a dataset
shaped the way we expect the real one to be (one protein, many ~80-nt RNA variants, a
continuous binding score) with three ingredients whose contributions are known exactly:

  1. an ADDITIVE motif term      -- a planted RBFOX-like motif GCAUG; more/better matches bind harder
  2. an EPISTATIC pair term      -- two positions that only help when BOTH are correct
  3. a STRUCTURE term            -- the motif only counts if it is predicted single-stranded
                                    (requires ViennaRNA; skipped with a warning if absent)
  4. noise                       -- so perfect prediction is impossible, like a real assay

If your model ladder cannot recover (1), it is broken. If it recovers (1) but not (2), you need
an interaction-aware head (M5). If (3) matters and your features ignore structure, the ViennaRNA
ablation in docs/03-strategy.md is worth doing on the real data.

Usage
-----
    python scripts/make_synthetic_library.py --n 20000 --out data/raw/synthetic_library.csv
    python scripts/make_synthetic_library.py --n 20000 --no-structure   # skip ViennaRNA
"""
from __future__ import annotations

import argparse
import math
import random
from pathlib import Path

ALPHABET = "ACGU"
MOTIF = "GCAUG"          # RBFOX-family recognition element, a real motif
EPI_POS = (12, 57)       # 0-based positions whose combination matters
EPI_GOOD = ("A", "C")    # the combination that helps
EPI_BONUS = 1.5


def random_seq(length: int, rng: random.Random) -> str:
    return "".join(rng.choice(ALPHABET) for _ in range(length))


def plant_motif(seq: str, rng: random.Random, n_copies: int) -> str:
    """Insert n_copies of MOTIF at random non-overlapping positions."""
    s = list(seq)
    taken: list[tuple[int, int]] = []
    for _ in range(n_copies):
        for _attempt in range(50):
            start = rng.randrange(0, len(s) - len(MOTIF))
            end = start + len(MOTIF)
            if all(end <= a or start >= b for a, b in taken):
                s[start:end] = list(MOTIF)
                taken.append((start, end))
                break
    return "".join(s)


def count_motifs(seq: str) -> int:
    """Non-overlapping exact occurrences of MOTIF."""
    count, i = 0, 0
    while (j := seq.find(MOTIF, i)) != -1:
        count += 1
        i = j + len(MOTIF)
    return count


def partial_motif_score(seq: str) -> float:
    """Best-match credit for near-misses, so the landscape is smooth, not a cliff."""
    best = 0
    k = len(MOTIF)
    for i in range(len(seq) - k + 1):
        matches = sum(1 for a, b in zip(seq[i : i + k], MOTIF) if a == b)
        best = max(best, matches)
    return best / k


def unpaired_fraction_at_motifs(seq: str) -> float:
    """
    Mean probability that motif positions are unpaired, via ViennaRNA base-pair probabilities.
    Returns 1.0 (i.e. 'fully accessible, no penalty') if ViennaRNA is unavailable.
    """
    try:
        import RNA  # ViennaRNA python bindings
    except ImportError:
        return 1.0

    fc = RNA.fold_compound(seq)
    fc.pf()  # partition function; fills base-pair probability matrix
    bpp = fc.bpp()
    n = len(seq)
    paired = [0.0] * (n + 1)
    for i in range(1, n + 1):
        for j in range(i + 1, n + 1):
            p = bpp[i][j]
            if p:
                paired[i] += p
                paired[j] += p

    positions: list[int] = []
    i = 0
    while (j := seq.find(MOTIF, i)) != -1:
        positions.extend(range(j, j + len(MOTIF)))
        i = j + len(MOTIF)
    if not positions:
        return 1.0
    return sum(max(0.0, 1.0 - paired[p + 1]) for p in positions) / len(positions)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n", type=int, default=20000, help="number of sequences")
    ap.add_argument("--length", type=int, default=80, help="RNA length (nt)")
    ap.add_argument("--noise", type=float, default=0.5, help="gaussian noise sd on the score")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--no-structure", action="store_true", help="skip the ViennaRNA accessibility term")
    ap.add_argument(
        "--library",
        choices=["random", "mutagenesis"],
        default="mutagenesis",
        help="random = i.i.d. sequences (no near-neighbours, so splits barely matter). "
             "mutagenesis = variants around a few parent sequences, which is what a real "
             "combinatorial library looks like and where a random split leaks badly. Default.",
    )
    ap.add_argument("--n-parents", type=int, default=5, help="for --library mutagenesis")
    ap.add_argument("--max-mut", type=int, default=12, help="max mutations from a parent")
    ap.add_argument("--out", type=Path, default=Path("data/raw/synthetic_library.csv"))
    args = ap.parse_args()

    rng = random.Random(args.seed)
    use_struct = not args.no_structure
    if use_struct:
        try:
            import RNA  # noqa: F401
        except ImportError:
            print("! ViennaRNA not importable -- dropping the structure term. "
                  "Install with: conda install -c bioconda viennarna")
            use_struct = False

    # Build the parent sequences for a mutagenesis-style library.
    parents: list[str] = []
    if args.library == "mutagenesis":
        for p in range(args.n_parents):
            base = random_seq(args.length, rng)
            # give some parents a motif so the library spans good and bad regions
            if p % 2 == 0:
                base = plant_motif(base, rng, 1)
            parents.append(base)

    def mutate(seq: str, n_mut: int) -> str:
        s = list(seq)
        for pos in rng.sample(range(len(s)), n_mut):
            s[pos] = rng.choice([c for c in ALPHABET if c != s[pos]])
        return "".join(s)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for idx in range(args.n):
        if args.library == "mutagenesis":
            parent_i = rng.randrange(len(parents))
            n_mut = rng.randint(1, args.max_mut)
            seq = mutate(parents[parent_i], n_mut)
        else:
            parent_i, n_mut = -1, -1
            # A mixture: most sequences random, a tail deliberately enriched for motifs, so the
            # score distribution is skewed the way selection-based assays usually are.
            n_copies = rng.choices([0, 0, 0, 1, 1, 2, 3], weights=[30, 15, 10, 25, 10, 7, 3])[0]
            seq = random_seq(args.length, rng)
            if n_copies:
                seq = plant_motif(seq, rng, n_copies)

        additive = 2.0 * count_motifs(seq) + 1.0 * partial_motif_score(seq)

        epi = 0.0
        if (seq[EPI_POS[0]], seq[EPI_POS[1]]) == EPI_GOOD:
            epi = EPI_BONUS

        access = unpaired_fraction_at_motifs(seq) if use_struct else 1.0

        score = additive * (0.4 + 0.6 * access) + epi + rng.gauss(0.0, args.noise)

        rows.append(
            {
                "rna_id": f"syn{idx:06d}",
                "rna_seq": seq,
                "parent": parent_i,
                "n_mut_from_parent": n_mut,
                "n_motifs": count_motifs(seq),
                "epistatic_pair_ok": int(epi > 0),
                "motif_accessibility": round(access, 4),
                "score": round(score, 4),
                # a binarised view, in case the real task turns out to be classification
                "binds": int(score > 2.0),
            }
        )

    import csv

    with args.out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    pos = sum(r["binds"] for r in rows)
    mean = sum(r["score"] for r in rows) / len(rows)
    var = sum((r["score"] - mean) ** 2 for r in rows) / len(rows)
    print(f"wrote {len(rows)} sequences -> {args.out}")
    print(f"  motif          : {MOTIF}  (planted, additive term)")
    print(f"  epistatic pair : positions {EPI_POS} == {EPI_GOOD}  (+{EPI_BONUS})")
    print(f"  structure term : {'ON (ViennaRNA)' if use_struct else 'OFF'}")
    print(f"  library        : {args.library}"
          + (f" ({args.n_parents} parents, 1-{args.max_mut} mutations each)"
             if args.library == "mutagenesis" else " (i.i.d. sequences)"))
    print(f"  score mean/sd  : {mean:.3f} / {math.sqrt(var):.3f}")
    print(f"  positives      : {pos} ({100 * pos / len(rows):.1f}%)")
    print()
    print("Next: python scripts/splits.py --data", args.out)


if __name__ == "__main__":
    main()
