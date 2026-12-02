"""How much anatomical diversity does a wildcard library actually contain?

`expectedRho` in the UI reads a learning curve measured in LABELS at the number of variants a
design yields. That silently treats a variant from a 4^k loop library as worth as much as a
variant from the existing library, which spans 48 design families and 112 anatomy cells. A
wildcard library sits on ONE backbone with k randomised positions, so its variants are far more
alike than that, and the curve read is optimistic by an unknown factor.

This script measures the factor's input: for each design the UI offers, enumerate all 4^k
sequences, fold each, and count how many distinct (upper stem, loop, bulge) cells the library
actually lands in -- and how concentrated it is, since 90% of a library sitting in two cells is
not diversity.

    python scripts/design_diversity.py

Output feeds the UI, which should show cells spanned next to variant count so the two are never
confused.
"""
from __future__ import annotations

import itertools
import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from arny import anatomy as A  # noqa: E402

NT = "ACGU"

PARTS = {
    "PP7": dict(ls5="UAAGG", bulge="A", us5="GUUU", loop="AUAUGG", us3="AAAC", ls3="CCUUA"),
    "MS2": dict(ls5="ACAUG", bulge="A", us5="GG", loop="AUUA", us3="CC", ls3="CAUGU"),
    "Qb": dict(ls5="AUGC", bulge="A", us5="AUGU", loop="CUA", us3="AGAC", ls3="AGCAU"),
}
WINDOW = {
    "PP7": (lambda u: u >= 4, {5, 6, 7, 8}, {0, 1, 2}),
    "MS2": (lambda u: u == 2, {4, 5}, {1, 2}),
    "Qb": (lambda u: 3 <= u <= 5, {3, 4, 5}, {1, 2}),
}
#: exactly the designs ui/index.html offers
DESIGNS = [
    ("PP7", 7, 1), ("PP7", 8, 0), ("PP7", 6, 2), ("PP7", 5, 3), ("PP7", 6, 1), ("PP7", 5, 1),
    ("MS2", 4, 1), ("MS2", 3, 2), ("MS2", 5, 3), ("MS2", 4, 4),
    ("Qb", 3, 1), ("Qb", 4, 4), ("Qb", 5, 3), ("Qb", 3, 2),
]


def enumerate_design(protein: str, loop_n: int, bulge_n: int) -> dict:
    import RNA
    p = PARTS[protein]
    ok_u, ok_l, ok_b = WINDOW[protein]
    k = loop_n + bulge_n
    cells: Counter = Counter()
    cells_in: Counter = Counter()
    inside = 0
    t0 = time.time()
    for combo in itertools.product(NT, repeat=k):
        bulge = "".join(combo[:bulge_n]) if bulge_n else p["bulge"]
        loop = "".join(combo[bulge_n:]) if loop_n else p["loop"]
        seq = p["ls5"] + bulge + p["us5"] + loop + p["us3"] + p["ls3"]
        ss, _ = RNA.fold(seq)
        a = A.parse(ss)
        cell = (a["upper_stem_bp"], a["loop_len"], a["bulge5"] + a["bulge3"])
        cells[cell] += 1
        if ok_u(cell[0]) and cell[1] in ok_l and cell[2] in ok_b:
            inside += 1
            cells_in[cell] += 1
    n = 4 ** k
    top = cells_in.most_common(1)[0][1] if cells_in else 0
    return dict(protein=protein, loop=loop_n, bulge=bulge_n, k=k, variants=n,
                in_window=inside / n, cells_total=len(cells), cells_in_window=len(cells_in),
                top_cell_share=(top / inside if inside else 0.0),
                effective_cells=round(_effective(cells_in), 2), secs=round(time.time() - t0, 1))


def _effective(c: Counter) -> float:
    """Inverse Simpson over the in-window cells: how many cells the library *behaves* like.

    A library with 90% of its mass in one cell and a long tail spans many cells and behaves like
    about one, which is the number that matters when asking how much a label is worth.
    """
    tot = sum(c.values())
    if not tot:
        return 0.0
    return 1.0 / sum((v / tot) ** 2 for v in c.values())


def main() -> None:
    rows = []
    print(f"{'design':22s} {'variants':>9s} {'in win':>7s} {'cells':>6s} {'in-win':>7s} "
          f"{'top share':>10s} {'effective':>10s}")
    for protein, loop_n, bulge_n in DESIGNS:
        r = enumerate_design(protein, loop_n, bulge_n)
        rows.append(r)
        print(f"{protein+' loop*'+str(loop_n)+'+bulge*'+str(bulge_n):22s} "
              f"{r['variants']:9d} {r['in_window']*100:6.1f}% {r['cells_total']:6d} "
              f"{r['cells_in_window']:7d} {r['top_cell_share']*100:9.1f}% "
              f"{r['effective_cells']:10.2f}   [{r['secs']}s]")
    out = ROOT / "runs" / "design" / "design_diversity.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    print(f"\nwrote {out}")
    print("\nRead `effective` as: the number of anatomy cells the library behaves like, by "
          "inverse Simpson.\nIt is the honest denominator when asking what one more variant of "
          "the same library buys.")


if __name__ == "__main__":
    main()
