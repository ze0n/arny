"""Score placements of N wildcards on a coat-protein backbone by what 4^N actually folds into.

The organisers ordered a 4^8 library "based on the paper". The paper never says to randomise
eight positions: its Fig. 3d mutates SNPs in the loop and the bulge only, and in the stems only
di-nucleotide mutations that PRESERVE pairing. A `*` in an ordered oligo is an independent
position and cannot express "and make the partner complementary", so the paper's method does not
translate into stem wildcards at all.

What it does translate into is a question of capacity, and the capacity is small:

    PP7  loop 6 nt + bulge 1 nt =  7 unpaired positions
    MS2  loop 4 nt + bulge 1 nt =  5
    Qb   loop 3 nt + bulge 1 nt =  4

So eight independent wildcards do not fit the unpaired region of any wild type, and the only way
to place them without spending some on paired positions is to lengthen the loop -- which is legal
for PCP (5-8 nt) and illegal for MCP (4-5 nt).

This script answers the empirical half. A loop is unpaired only while nothing inside it can pair
with anything else; a randomised 8-mer can pair with itself or reach into the stem. So for each
candidate placement it enumerates all 4^N sequences, folds each, and reports how many land inside
that protein's tolerated anatomy.

    python scripts/wildcard_design.py              # the candidate table
    python scripts/wildcard_design.py --exact      # also the exact-structure fraction

Caveats that belong next to any number this prints:
  * MFE fold only, via RNA.fold -- the same basis as the shipped `structure` column and as the
    paper's own RNAfold use. Ensemble diversity is not considered.
  * "Inside the tolerated anatomy" is necessary, not sufficient: sequence still decides binding.
  * The PP7 and MS2 windows are quoted from the paper. The Qb window is a READING of
    "between the two" -- the dataset README declines to state one, so treat Qb rows as the
    least trustworthy here.
"""
from __future__ import annotations

import argparse
import itertools
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from arny import anatomy as A  # noqa: E402

NT = "ACGU"

#: each wild type split by its context string from arny.anatomy.contexts
PARTS = {
    "PP7": dict(ls5="UAAGG", bulge="A", us5="GUUU", loop="AUAUGG", us3="AAAC", ls3="CCUUA"),
    "MS2": dict(ls5="ACAUG", bulge="A", us5="GG", loop="AUUA", us3="CC", ls3="CAUGU"),
    "Qb": dict(ls5="AUGC", bulge="A", us5="AUGU", loop="CUA", us3="AGAC", ls3="AGCAU"),
}

#: (upper-stem predicate, allowed loop lengths, allowed bulge sizes)
WINDOW = {
    "PP7": (lambda u: u >= 4, {5, 6, 7, 8}, {0, 1, 2}),      # paper: Fig 4 summary
    "MS2": (lambda u: u == 2, {4, 5}, {1, 2}),               # paper: bulge required, 2 bp stem
    "Qb": (lambda u: 3 <= u <= 5, {3, 4, 5}, {1, 2}),        # OUR reading of "between the two"
}

CANDIDATES = [
    ("PP7", 8, 0), ("PP7", 7, 1), ("PP7", 6, 2), ("PP7", 5, 3),
    ("MS2", 5, 3), ("MS2", 4, 4), ("MS2", 4, 1), ("MS2", 3, 2),
    ("Qb", 5, 3), ("Qb", 4, 4), ("Qb", 3, 1), ("Qb", 3, 2),
]


def template(protein: str, loop_n: int, bulge_n: int) -> tuple[str, str]:
    """(star template, number of wildcards)."""
    p = PARTS[protein]
    loop = "*" * loop_n if loop_n else p["loop"]
    bulge = "*" * bulge_n if bulge_n else p["bulge"]
    return p["ls5"] + bulge + p["us5"] + loop + p["us3"] + p["ls3"], loop_n + bulge_n


def score(protein: str, loop_n: int, bulge_n: int, exact: bool = False) -> dict:
    import RNA

    p = PARTS[protein]
    tmpl, nwild = template(protein, loop_n, bulge_n)
    if nwild == 0:
        raise ValueError("no wildcards requested")
    ok_u, ok_l, ok_b = WINDOW[protein]
    target = None
    if exact:
        target = ("(" * len(p["ls5"]) + "." * (bulge_n or len(p["bulge"]))
                  + "(" * len(p["us5"]) + "." * (loop_n or len(p["loop"]))
                  + ")" * len(p["us3"]) + ")" * len(p["ls3"]))
    inside = exact_hits = 0
    anat: Counter = Counter()
    t0 = time.time()
    n = 4 ** nwild
    for combo in itertools.product(NT, repeat=nwild):
        bulge = "".join(combo[:bulge_n]) if bulge_n else p["bulge"]
        loop = "".join(combo[bulge_n:]) if loop_n else p["loop"]
        seq = p["ls5"] + bulge + p["us5"] + loop + p["us3"] + p["ls3"]
        ss, _ = RNA.fold(seq)
        a = A.parse(ss)
        bt = a["bulge5"] + a["bulge3"]
        if ok_u(a["upper_stem_bp"]) and a["loop_len"] in ok_l and bt in ok_b:
            inside += 1
        if target is not None and ss == target:
            exact_hits += 1
        anat[(a["upper_stem_bp"], a["loop_len"], bt)] += 1
    return dict(protein=protein, loop_n=loop_n, bulge_n=bulge_n, nwild=nwild, size=n,
                inside=inside, frac=inside / n, exact=exact_hits, template=tmpl,
                length=len(seq), secs=round(time.time() - t0, 1), top=anat.most_common(4))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--exact", action="store_true",
                    help="also count folds matching the intended structure exactly")
    ap.add_argument("--protein", default="", help="limit to one of PP7,MS2,Qb")
    args = ap.parse_args()

    cands = [c for c in CANDIDATES if not args.protein or c[0] == args.protein]
    hdr = f"{'protein':8s} {'loop*':>6s} {'bulge*':>7s} {'N':>2s} {'4^N':>8s} {'in-window':>10s} {'%':>7s}"
    if args.exact:
        hdr += f" {'exact %':>8s}"
    print(hdr + "  template")
    rows = []
    for prot, ln, bn in cands:
        r = score(prot, ln, bn, exact=args.exact)
        rows.append(r)
        line = (f"{prot:8s} {ln:6d} {bn:7d} {r['nwild']:2d} {r['size']:8d} "
                f"{r['inside']:10d} {100*r['frac']:6.2f}%")
        if args.exact:
            line += f" {100*r['exact']/r['size']:7.2f}%"
        print(line + f"  {r['template']}")

    best = max(rows, key=lambda r: r["frac"])
    print(f"\nbest placement: {best['protein']}, {best['loop_n']} in the loop and "
          f"{best['bulge_n']} in the bulge -> {best['inside']} of {best['size']} "
          f"({100*best['frac']:.2f}%) inside the tolerated anatomy")
    print("\nmost common resulting anatomies (upper stem bp, loop nt, bulge nt):")
    for r in rows:
        print(f"  {r['protein']:4s} loop*{r['loop_n']}+bulge*{r['bulge_n']}: " +
              "  ".join(f"{k}:{v}" for k, v in r["top"]))


if __name__ == "__main__":
    main()
