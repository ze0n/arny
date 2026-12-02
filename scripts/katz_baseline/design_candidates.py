"""Design stage: pick candidate RNA aptamers for a target protein.

This is the selection step behind Fig. 6a of Katz et al. 2021. The generation
and scoring upstream of it is the authors' own path, unchanged:

    whole_library.py --createseqs 1 --predict 1

which enumerates every mutant at Hamming distance 3..4 from each wild-type site
(1,850,094 sequences = sum over L,d of C(L,d)*3^d), samples SYNRBP_SAMPLE_SIZE
of them, folds each with RNAfold, parses the secondary structure in Octave, and
scores all three published whole-library models. That writes
temporary/Predictions_from_run_N.csv with columns seq, MS2, Qb, PP7.

This script replaces only the *selection*, because the upstream
create_single_double_binders.py has two problems:

  1. `Nsequences = 20` is declared and never used. The greedy diversity filter
     therefore never stops: it walks every candidate in the quadrant and
     compares it against an unboundedly growing accepted list, which is why
     that step never completed at 1M scale. Here the loop stops once it has
     the requested number.
  2. It hard-codes p1/p2/p3 = Qb/PP7/MS2 and only ever emits that one
     pairing. Here the target (and optional co-target) are arguments, so you
     can design for any protein.

Selection follows the paper's own quadrant logic at its thresholds:

    specific : target > 3.5  and every other protein < 0
    dual     : target > 3.5  and co-target > 3.5  and the third < 0

Candidates are ranked by margin -- how far the target score sits above the
best competing protein -- so the strongest and most selective come first,
rather than whatever order the prediction file happened to be in. Sequences
already present in the measured library are dropped, as upstream does.

A caveat that belongs on every output of this stage: the whole-library models
rank far better than they calibrate. PP7's model puts only 14 of 17,177
measured rows above 3.5 where 1,868 truly are. So a predicted score above 3.5
is a strong *relative* signal and a weak *absolute* one, and the ranking
matters more than the number. These are wet-lab candidates, not conclusions.
"""
import argparse
import os
import sys

import pandas as pd

PROTEINS = ["PP7", "MS2", "Qb"]
POS_THRESH = 3.5   # the paper's binder threshold: pos-control mean minus 1 sd
NEG_THRESH = 0.0


def levenshtein(s1, s2):
    """Edit distance. Same semantics as utiles.levenshteinDistance."""
    if len(s1) < len(s2):
        s1, s2 = s2, s1
    prev = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        cur = [i + 1]
        for j, c2 in enumerate(s2):
            cur.append(min(prev[j + 1] + 1, cur[j] + 1, prev[j] + (c1 != c2)))
        prev = cur
    return prev[-1]


def diverse_subset(seqs, n, mindist, seeded=()):
    """Greedy: keep a sequence only if it is >= mindist from everything kept.

    Unlike upstream, this stops as soon as n are accepted, which turns the
    step from quadratic-in-the-quadrant into linear-in-n.
    """
    kept = []
    blocked = list(seeded)
    for s in seqs:
        if len(kept) >= n:
            break
        if all(levenshtein(s, t) >= mindist for t in blocked):
            kept.append(s)
            blocked.append(s)
    return kept


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--target", required=True, choices=PROTEINS,
                    help="protein the candidates should bind")
    ap.add_argument("--cotarget", choices=PROTEINS, default=None,
                    help="second protein to also bind (dual-binder design)")
    ap.add_argument("--run", type=int, default=-1,
                    help="prediction run index; -1 = the latest")
    ap.add_argument("--nseq", type=int, default=20,
                    help="how many candidates to emit (upstream's unused Nsequences)")
    ap.add_argument("--mindist", type=int, default=4,
                    help="minimum edit distance between emitted candidates")
    ap.add_argument("--pos", type=float, default=POS_THRESH)
    ap.add_argument("--neg", type=float, default=NEG_THRESH)
    ap.add_argument("--out", default="output_files",
                    help="directory for the candidate CSV")
    args = ap.parse_args()

    if args.cotarget == args.target:
        sys.exit("--cotarget must differ from --target")

    run = args.run
    if run == -1:
        run = int(pd.read_csv("temporary/RunNum.csv")["Num"].iloc[0])
    pred_path = f"temporary/Predictions_from_run_{run}.csv"
    if not os.path.exists(pred_path):
        sys.exit(f"no predictions at {pred_path}; run whole_library.py "
                 f"--createseqs 1 --predict 1 first")

    df = pd.read_csv(pred_path)
    for p in PROTEINS:
        if p not in df.columns:
            sys.exit(f"{pred_path} has no column {p}; columns are {list(df.columns)}")
    df = df.drop_duplicates(subset=["seq"]).reset_index(drop=True)

    others = [p for p in PROTEINS if p not in (args.target, args.cotarget)]
    wanted = [args.target] + ([args.cotarget] if args.cotarget else [])

    mode = "dual" if args.cotarget else "specific"
    print(f"=== design mode={mode}  target={args.target}"
          f"{'  cotarget=' + args.cotarget if args.cotarget else ''}")
    print(f"    scored candidates available: {len(df)}")
    print(f"    rule: {' and '.join(f'{p} > {args.pos}' for p in wanted)}"
          f" and {' and '.join(f'{p} < {args.neg}' for p in others)}")

    hit = pd.Series(True, index=df.index)
    for p in wanted:
        hit &= df[p] > args.pos
    for p in others:
        hit &= df[p] < args.neg
    cand = df[hit].copy()
    print(f"    passing the rule: {len(cand)}")
    if cand.empty:
        print("    nothing passed. The published models are poorly calibrated "
              "(PP7 puts 14/17177 measured rows above 3.5), so this quadrant "
              "is sparse by construction -- raise SYNRBP_SAMPLE_SIZE or relax "
              "--pos/--neg.")
        return

    # margin: how far the weakest wanted protein sits above the best competitor
    cand["margin"] = cand[wanted].min(axis=1) - cand[others].max(axis=1)
    cand = cand.sort_values("margin", ascending=False).reset_index(drop=True)

    # upstream strips a trailing base before the library check; it appends a
    # pad base during encoding, so the comparable sequence is seq[:-1].
    cand["seq_core"] = cand["seq"].astype(str).str.upper().str[:-1]

    known = set()
    for p in PROTEINS:
        s = pd.read_excel("data/Data.xlsx", p)["seq"].astype(str).str.upper()
        known |= set(s)
    before = len(cand)
    cand = cand[~cand["seq_core"].isin(known)].reset_index(drop=True)
    print(f"    already in the measured library, dropped: {before - len(cand)}")

    picked = diverse_subset(list(cand["seq_core"]), args.nseq, args.mindist)
    out = cand[cand["seq_core"].isin(picked)].copy()
    # preserve the greedy order
    out["__o"] = out["seq_core"].map({s: i for i, s in enumerate(picked)})
    out = out.sort_values("__o").drop(columns="__o")

    rbps = pd.read_csv("data/RBPs.csv")
    wt = dict(zip(rbps["name"], rbps["wt"].astype(str).str.upper()))
    for p in PROTEINS:
        out[f"editdist_{p}"] = [levenshtein(s, wt[p]) for s in out["seq_core"]]

    cols = (["seq_core", "margin"] + PROTEINS
            + [f"editdist_{p}" for p in PROTEINS])
    out = out[cols].rename(columns={"seq_core": "sequence"})

    os.makedirs(args.out, exist_ok=True)
    name = (f"candidates_{args.target}"
            + (f"_{args.cotarget}_dual" if args.cotarget else "_specific")
            + f"_run{run}.csv")
    path = os.path.join(args.out, name)
    out.to_csv(path, index=False)
    print(f"    emitted {len(out)} candidates (requested {args.nseq}, "
          f"min edit distance {args.mindist}) -> {path}")
    print()
    print(out.to_string(index=False, float_format=lambda v: f"{v:8.3f}"))
    print()
    print("These are wet-lab candidates. The models rank much better than they "
          "calibrate, so trust the ordering, not the absolute scores.")


if __name__ == "__main__":
    main()
