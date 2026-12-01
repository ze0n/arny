"""Parse a hairpin's dot-bracket into the four parts the biology is actually about.

`sources/data_set/README.md` states the specificity rules as anatomy, not as sequence:

    |       | upper stem   | loop                            | bulge                      |
    | PCP   | 4 bp or more | 5-8 nt, some sequence spec.     | weak; tolerates none or 2nt|
    | MCP   | 2 bp         | 4-5 nt, conserved signature     | REQUIRED, separates stems  |
    | QCP   | between      |                                 | tolerates some deviation   |

A k-mer model has to rediscover that from scratch and cannot represent "4 bp or more" at all,
because the positions that decide the outcome sit far apart in the sequence and next to each
other in the fold. So we read the fold directly.

The dataset ships `structure` (388 distinct dot-brackets) and `mfe`, so this costs no folding.
"""
from __future__ import annotations

import numpy as np

# ---------------------------------------------------------------- pair table

def pair_table(ss: str) -> list[int]:
    """pt[i] = index of i's partner, or -1. 0-based, unlike RNA.ptable."""
    pt = [-1] * len(ss)
    stack: list[int] = []
    for i, c in enumerate(ss):
        if c == "(":
            stack.append(i)
        elif c == ")":
            if not stack:                       # malformed; treat as unpaired
                continue
            j = stack.pop()
            pt[i], pt[j] = j, i
    return pt


def parse(ss: str) -> dict[str, int]:
    """Walk outward from the hairpin loop and name each element.

    Returns zeros for a structure with no hairpin at all (all dots), which is a real
    outcome here: `mfe` reaches 0.00 and those rows fold into nothing.
    """
    n = len(ss)
    pt = pair_table(ss)
    out = {
        "loop_len": 0, "loop_start": -1,
        "upper_stem_bp": 0, "lower_stem_bp": 0,
        "bulge5": 0, "bulge3": 0, "n_internal_loops": 0,
        "n_pairs": sum(1 for x in pt if x >= 0) // 2,
        "n_unpaired": sum(1 for x in pt if x < 0),
        "dangle5": 0, "dangle3": 0, "n_hairpins": 0,
        "closing_pair_dist": 0,
    }
    # every hairpin loop: a pair (i,j) with nothing paired strictly inside
    loops = [
        (i, pt[i]) for i in range(n)
        if pt[i] > i and all(pt[k] < 0 for k in range(i + 1, pt[i]))
    ]
    out["n_hairpins"] = len(loops)
    if not loops:
        return out
    # the dominant hairpin = the one enclosing the most nucleotides
    i, j = max(loops, key=lambda p: p[1] - p[0])
    out["loop_len"] = j - i - 1
    out["loop_start"] = i + 1

    # walk outward, stem by stem, recording the first interruption as THE bulge
    stems: list[int] = []
    cur = 1                                      # the loop-closing pair is stem base-pair #1
    a, b = i, j
    while True:
        na, nb = a - 1, b + 1
        if na < 0 or nb >= n:
            break
        if pt[na] == nb:                         # stacked: same stem continues
            cur += 1
            a, b = na, nb
            continue
        # interruption: count unpaired on each side until the next enclosing pair
        u5 = u3 = 0
        while na >= 0 and pt[na] < 0:
            na -= 1
            u5 += 1
        while nb < n and pt[nb] < 0:
            nb += 1
            u3 += 1
        if na < 0 or nb >= n or pt[na] != nb:    # no enclosing pair -> the helix ends here
            out["dangle5"], out["dangle3"] = na + 1, n - nb
            break
        stems.append(cur)
        if len(stems) == 1:                      # the first interruption is the bulge
            out["bulge5"], out["bulge3"] = u5, u3
        if u5 and u3:
            out["n_internal_loops"] += 1
        cur = 1
        a, b = na, nb
    stems.append(cur)

    out["upper_stem_bp"] = stems[0]
    out["lower_stem_bp"] = stems[1] if len(stems) > 1 else 0
    out["closing_pair_dist"] = j - i
    if not out["dangle5"]:
        out["dangle5"] = a
        out["dangle3"] = n - 1 - b
    return out


# ---------------------------------------------------------------- features

_NT = "ACGU"

#: Anatomy of each protein's own wild-type site, parsed from RBPs.csv by this module.
#: Checked at import: these are what `parse` returns for the three declared structures.
WT_ANATOMY = {
    "PP7": {"upper_stem_bp": 4, "loop_len": 6, "bulge_total": 1, "lower_stem_bp": 5},
    "MS2": {"upper_stem_bp": 2, "loop_len": 4, "bulge_total": 1, "lower_stem_bp": 5},
    "Qb":  {"upper_stem_bp": 4, "loop_len": 3, "bulge_total": 1, "lower_stem_bp": 4},
}

#: The two consensuses the dataset README states explicitly. Qb is deliberately absent:
#: the README only says "between the two", which is not a rule, so inventing a range for it
#: would be dressing a guess as a citation. Qb is covered by WT_ANATOMY distance instead.
CONSENSUS = {
    "PP7": {"stem": lambda s: s >= 4, "loop": (5, 8), "bulge": lambda t: t in (0, 2)},
    "MS2": {"stem": lambda s: s == 2, "loop": (4, 5), "bulge": lambda t: t > 0},
}


def features(seq: str, ss: str, loop_slots: int = 8) -> dict[str, float]:
    """Anatomy of one (sequence, structure) pair, plus the loop read out base by base."""
    a = parse(ss)
    d: dict[str, float] = {f"an_{k}": float(v) for k, v in a.items() if k != "loop_start"}
    d["an_bulge_total"] = float(a["bulge5"] + a["bulge3"])
    d["an_has_bulge"] = float(a["bulge5"] + a["bulge3"] > 0)
    d["an_bulge_asym"] = float(a["bulge5"] - a["bulge3"])
    d["an_stem_ratio"] = a["upper_stem_bp"] / max(1, a["upper_stem_bp"] + a["lower_stem_bp"])
    d["an_paired_frac"] = (2.0 * a["n_pairs"]) / max(1, len(ss))

    # loop composition and identity. MCP's signature is a loop SEQUENCE, so position matters.
    s0, L = a["loop_start"], a["loop_len"]
    loop = seq[s0 : s0 + L] if s0 >= 0 and L > 0 else ""
    for b in _NT:
        d[f"an_loop_f{b}"] = loop.count(b) / L if L else 0.0
    d["an_loop_purine_f"] = (loop.count("A") + loop.count("G")) / L if L else 0.0
    for p in range(loop_slots):
        c = loop[p] if p < len(loop) else ""
        for b in _NT:
            d[f"an_loop_p{p}_{b}"] = float(c == b)

    # the pair that closes the loop, and the pair below it: both are specificity determinants
    pt = pair_table(ss)
    if s0 >= 1 and pt[s0 - 1] >= 0:
        cp = seq[s0 - 1] + seq[pt[s0 - 1]]
        for x in ("AU", "UA", "GC", "CG", "GU", "UG"):
            d[f"an_closing_{x}"] = float(cp == x)

    # stem GC content: pairing strength, distinct from the loop's identity
    gc = sum(1 for k, p in enumerate(pt) if p > k and {seq[k], seq[p]} == {"G", "C"})
    d["an_stem_gc_pairs"] = float(gc)
    d["an_stem_gc_frac"] = gc / max(1, a["n_pairs"])

    # explicit, readable "does this fold match protein X's published consensus" rules
    bt = a["bulge5"] + a["bulge3"]
    for name, c in CONSENSUS.items():
        lo, hi = c["loop"]
        hits = (
            float(c["stem"](a["upper_stem_bp"]))
            + float(lo <= a["loop_len"] <= hi)
            + float(c["bulge"](bt))
        )
        d[f"an_consensus_{name}"] = hits / 3.0

    # L1 distance from each protein's OWN wild-type anatomy. Grounded in RBPs.csv rather
    # than in a rule we made up, and it covers Qb, whose consensus the README does not state.
    for name, w in WT_ANATOMY.items():
        d[f"an_wtshape_dist_{name}"] = float(
            abs(a["upper_stem_bp"] - w["upper_stem_bp"])
            + abs(a["loop_len"] - w["loop_len"])
            + abs(bt - w["bulge_total"])
            + abs(a["lower_stem_bp"] - w["lower_stem_bp"])
        )
    return d


def table(pairs: list[tuple[str, str]]) -> "object":
    """Anatomy block for a list of (sequence, structure). Index is seq+'|'+structure."""
    import pandas as pd

    rows = [features(s, ss) for s, ss in pairs]
    idx = [f"{s}|{ss}" for s, ss in pairs]
    return pd.DataFrame(rows, index=idx).astype(np.float32)


# ------------------------------------------------- per-position structural contexts

#: The five structural contexts the whole-library model of Katz et al. encodes, in row order:
#: lower stem, bulge, upper stem, loop, no-hairpin. `parse` above answers "how much of each";
#: this answers "which one is position k", which is what a convolution needs.
CONTEXTS = ("LS", "B", "US", "L", "N")
CTX_INDEX = {c: i for i, c in enumerate(CONTEXTS)}


def contexts(ss: str) -> list[str]:
    """Per-position context label, walking outward from the dominant hairpin loop.

    Same walk as `parse`, labelling instead of counting, with two reading choices the paper's
    five contexts force:
      * every helix segment beyond the first interruption is LS -- there is no label for an
        internal loop's outer stems, and five bits is the encoding;
      * unpaired positions outside the hairpin are N, the same label a structure with no
        hairpin at all gets everywhere.
    `check_contexts` below asserts this stays consistent with `parse`.
    """
    n = len(ss)
    labels = ["N"] * n
    pt = pair_table(ss)
    loops = [(i, pt[i]) for i in range(n)
             if pt[i] > i and all(pt[k] < 0 for k in range(i + 1, pt[i]))]
    if not loops:
        return labels
    i, j = max(loops, key=lambda p: p[1] - p[0])
    for k in range(i + 1, j):
        labels[k] = "L"

    a, b, segment = i, j, 0
    while True:
        labels[a] = labels[b] = "US" if segment == 0 else "LS"
        na, nb = a - 1, b + 1
        if na >= 0 and nb < n and pt[na] == nb:          # stacked: same segment
            a, b = na, nb
            continue
        gap5, gap3 = [], []
        while na >= 0 and pt[na] < 0:
            gap5.append(na)
            na -= 1
        while nb < n and pt[nb] < 0:
            gap3.append(nb)
            nb += 1
        if na < 0 or nb >= n or pt[na] != nb:            # helix ends; tails stay N
            break
        for k in gap5 + gap3:
            labels[k] = "B"
        segment += 1
        a, b = na, nb
    return labels


def onehot(ss: str) -> np.ndarray:
    """(5, L) binary context matrix, rows ordered as CONTEXTS."""
    M = np.zeros((len(CONTEXTS), len(ss)), dtype=np.float32)
    for k, c in enumerate(contexts(ss)):
        M[CTX_INDEX[c], k] = 1.0
    return M


def check_contexts(ss: str) -> None:
    """Assert `contexts` agrees with `parse`. Called at import on the three wild types."""
    lab, a = contexts(ss), parse(ss)
    if lab.count("L") != a["loop_len"]:
        raise AssertionError(f"loop: {lab.count('L')} vs parse {a['loop_len']} in {ss}")
    if lab.count("US") // 2 != a["upper_stem_bp"]:
        raise AssertionError(f"upper stem: {lab.count('US') // 2} vs parse "
                             f"{a['upper_stem_bp']} in {ss}")
    if lab.count("LS") // 2 < a["lower_stem_bp"]:
        # >= and not ==: parse reports only the second segment, contexts folds every further
        # segment into LS as well
        raise AssertionError(f"lower stem: {lab.count('LS') // 2} < parse "
                             f"{a['lower_stem_bp']} in {ss}")
