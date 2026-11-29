#!/usr/bin/env python
"""
Synthetic APTAMER x PROTEIN dataset with a realistic brightness readout.

This is the dry-run rig: it mimics the confirmed shape of the InterfaceHack data so the whole
pipeline can be built and tested BEFORE the real dataset lands on 30 November. Everything here
has a known ground truth, so you can check that your pipeline recovers what you planted.

What is simulated, and why each piece matters
---------------------------------------------
latent affinity   : electrostatic complementarity (protein charge x aptamer length)
                    + a sequence motif the protein recognises
                    + motif accessibility (a motif buried in a stem does not count)
                    - homodimer penalty (an aptamer stuck to itself cannot bind)
                    + epistatic pair term
brightness        : B_max - (B_max - B_min) * sigmoid(k * (affinity - theta))
                    i.e. INVERTED and SATURATING, exactly like the real autorepressor readout
censoring         : values clipped at the circuit floor/ceiling -> ties that are not real ties
plate effects     : per-plate offset + edge-well penalty (a classic wet-lab artifact)
dead proteins     : a fraction of proteins "do not express" -> ALL their pairs read bright,
                    regardless of binding. The classic confounder. Ground truth is recorded.
replicates        : n measurements per pair with noise -> lets you compute the REPLICATE CEILING
missingness       : a fraction of pairs are simply not measured

Ground-truth columns (prefixed `true_`) are for checking your pipeline. Drop them before training.

Usage
-----
    python scripts/make_synthetic_pairs.py --n-proteins 40 --n-aptamers 600 --out data/raw/pairs.csv
    python scripts/make_synthetic_pairs.py --demo
"""
from __future__ import annotations

import argparse
import csv
import math
import random
from pathlib import Path

NT = "ACGU"
AA = "ACDEFGHIKLMNPQRSTVWY"
POSITIVE = set("KR")
NEGATIVE = set("DE")


# ----------------------------------------------------------------- generators

def make_protein(rng: random.Random, basic: bool) -> str:
    """Basic proteins are K/R-rich (good for binding a polyanion), acidic ones are D/E-rich."""
    n = rng.randint(90, 260)
    if basic:
        weights = {a: (6.0 if a in POSITIVE else 0.4 if a in NEGATIVE else 1.0) for a in AA}
    else:
        weights = {a: (0.4 if a in POSITIVE else 5.0 if a in NEGATIVE else 1.0) for a in AA}
    pool, w = list(weights), [weights[a] for a in weights]
    return "".join(rng.choices(pool, weights=w, k=n))


def net_charge(seq: str) -> float:
    return sum(1 for c in seq if c in POSITIVE) - sum(1 for c in seq if c in NEGATIVE)


def make_aptamer_families(rng: random.Random, n_families: int, length: int) -> list[str]:
    """Family founders. Half carry the recognition motif, as a SELEX pool would."""
    founders = []
    for i in range(n_families):
        s = [rng.choice(NT) for _ in range(length)]
        if i % 2 == 0:  # plant the motif
            pos = rng.randrange(5, length - 10)
            s[pos : pos + 5] = list("GCAUG")
        founders.append("".join(s))
    return founders


def mutate(seq: str, k: int, rng: random.Random) -> str:
    s = list(seq)
    for p in rng.sample(range(len(s)), k):
        s[p] = rng.choice([c for c in NT if c != s[p]])
    return "".join(s)


# ----------------------------------------------------------------- RNA physics

def rna_terms(seq: str, cache: dict) -> tuple[float, float, float]:
    """(accessibility of the motif, ensemble diversity, homodimer dG). Falls back without ViennaRNA."""
    if seq in cache:
        return cache[seq]
    try:
        import RNA
    except ImportError:
        gc = sum(1 for c in seq if c in "GC") / len(seq)
        out = (1.0 - gc, 10.0 * gc, -2.0 * gc)   # crude stand-ins
        cache[seq] = out
        return out

    fc = RNA.fold_compound(seq)
    mfe_ss, mfe = fc.mfe()
    fc.exp_params_rescale(mfe)
    fc.pf()
    bpp = fc.bpp()
    n = len(seq)
    paired = [0.0] * (n + 1)
    for i in range(1, n + 1):
        for j in range(i + 1, n + 1):
            if bpp[i][j]:
                paired[i] += bpp[i][j]
                paired[j] += bpp[i][j]

    idx = seq.find("GCAUG")
    if idx == -1:
        access = sum(max(0.0, 1 - paired[i]) for i in range(1, n + 1)) / n
    else:
        access = sum(max(0.0, 1 - paired[i + 1]) for i in range(idx, idx + 5)) / 5

    try:
        diversity = fc.mean_bp_distance()
    except Exception:  # noqa: BLE001
        diversity = float("nan")
    try:
        _, dmfe = RNA.fold_compound(seq + "&" + seq).mfe_dimer()
        dimer_dg = dmfe - 2 * mfe
    except Exception:  # noqa: BLE001
        dimer_dg = 0.0

    out = (access, diversity, dimer_dg)
    cache[seq] = out
    return out


# ----------------------------------------------------------------- main

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n-proteins", type=int, default=40)
    ap.add_argument("--n-aptamers", type=int, default=600)
    ap.add_argument("--n-families", type=int, default=12, help="aptamer families (SELEX-like)")
    ap.add_argument("--length", type=int, default=80)
    ap.add_argument("--pairs-per-protein", type=int, default=120, help="sparse matrix fill")
    ap.add_argument("--replicates", type=int, default=3)
    ap.add_argument("--dead-protein-frac", type=float, default=0.12, help="proteins that do not express")
    ap.add_argument("--noise", type=float, default=0.06, help="replicate noise sd (brightness units)")
    ap.add_argument("--plate-size", type=int, default=96)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", type=Path, default=Path("data/raw/synthetic_pairs.csv"))
    ap.add_argument("--demo", action="store_true")
    args = ap.parse_args()

    if args.demo:
        args.n_proteins, args.n_aptamers, args.pairs_per_protein = 12, 80, 20

    rng = random.Random(args.seed)

    # --- proteins
    proteins, prot_meta = [], []
    for i in range(args.n_proteins):
        basic = rng.random() < 0.5
        s = make_protein(rng, basic)
        dead = rng.random() < args.dead_protein_frac
        proteins.append(s)
        prot_meta.append({"protein_id": f"P{i:03d}", "charge": net_charge(s), "dead": dead})

    charges = [m["charge"] for m in prot_meta]
    cmin, cmax = min(charges), max(charges)
    for m in prot_meta:
        m["charge_norm"] = (m["charge"] - cmin) / (cmax - cmin + 1e-9)

    # --- aptamers: families with within-family mutants (SELEX-like near-duplicates)
    founders = make_aptamer_families(rng, args.n_families, args.length)
    aptamers, apt_meta = [], []
    for i in range(args.n_aptamers):
        fam = rng.randrange(args.n_families)
        s = mutate(founders[fam], rng.randint(0, 10), rng)
        aptamers.append(s)
        apt_meta.append({"aptamer_id": f"A{i:04d}", "family": fam})

    cache: dict = {}
    print(f"folding {len(set(aptamers))} unique aptamers ...", flush=True)
    for s in set(aptamers):
        rna_terms(s, cache)

    # --- circuit parameters
    B_MIN, B_MAX, K, THETA = 0.08, 1.00, 2.2, 0.0
    FLOOR, CEIL = 0.10, 0.97          # measurable range -> censoring

    rows = []
    n_plates = 0
    for pi, pm in enumerate(prot_meta):
        chosen = rng.sample(range(args.n_aptamers), min(args.pairs_per_protein, args.n_aptamers))
        for ai in chosen:
            apt = aptamers[ai]
            am = apt_meta[ai]
            access, diversity, dimer_dg = cache[apt]

            # ---- latent affinity (higher = tighter binding)
            motif = 1.0 if "GCAUG" in apt else 0.0
            electro = 2.2 * pm["charge_norm"]                       # polyanion likes basic proteins
            recog = 1.6 * motif * access                            # motif only counts if accessible
            floppy = -0.04 * (diversity if diversity == diversity else 0.0)
            selfstick = 0.05 * dimer_dg                             # dimer_dg is negative => penalty
            epi = 0.8 if (apt[12], apt[57]) == ("A", "C") else 0.0
            affinity = electro + recog + floppy + selfstick + epi - 1.2 + rng.gauss(0, 0.15)

            # ---- circuit transfer: inverted, saturating
            bright_true = B_MAX - (B_MAX - B_MIN) / (1 + math.exp(-K * (affinity - THETA)))
            if pm["dead"]:
                bright_true = B_MAX * 0.97     # dead protein -> always bright, whatever the binding

            # ---- plate assignment + artifacts
            plate = len(rows) // args.plate_size
            n_plates = max(n_plates, plate + 1)
            well = len(rows) % args.plate_size
            row_i, col_i = divmod(well, 12)
            edge = row_i in (0, 7) or col_i in (0, 11)
            plate_offset = ((plate * 7919) % 100) / 100 * 0.08 - 0.04   # deterministic per plate
            bright_plate = bright_true + plate_offset + (0.05 if edge else 0.0)

            # ---- replicates, noise, censoring
            reps = []
            for _ in range(args.replicates):
                v = bright_plate + rng.gauss(0, args.noise)
                reps.append(min(CEIL, max(FLOOR, v)))        # <-- censoring happens here
            mean_b = sum(reps) / len(reps)
            sd_b = (sum((r - mean_b) ** 2 for r in reps) / len(reps)) ** 0.5

            rows.append(
                {
                    "pair_id": f"{pm['protein_id']}_{am['aptamer_id']}",
                    "protein_id": pm["protein_id"],
                    "aptamer_id": am["aptamer_id"],
                    "protein_seq": proteins[pi],
                    "aptamer_seq": apt,
                    "plate": plate,
                    "well_row": row_i,
                    "well_col": col_i,
                    "brightness": round(mean_b, 4),
                    "brightness_sd": round(sd_b, 4),
                    **{f"rep{j+1}": round(r, 4) for j, r in enumerate(reps)},
                    "censored": int(mean_b <= FLOOR + 1e-6 or mean_b >= CEIL - 1e-6),
                    # ---- ground truth, drop before training
                    "true_affinity": round(affinity, 4),
                    "true_family": am["family"],
                    "true_protein_dead": int(pm["dead"]),
                    "true_has_motif": int(motif),
                    "true_motif_access": round(access, 4),
                }
            )

    rng.shuffle(rows)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        wr.writerows(rows)

    # --- report, including the replicate ceiling
    import statistics as st

    r1 = [r["rep1"] for r in rows]
    r2 = [r["rep2"] for r in rows] if args.replicates > 1 else r1

    def pearson(a, b):
        ma, mb = st.mean(a), st.mean(b)
        num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
        den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
        return num / den if den else float("nan")

    cens = sum(r["censored"] for r in rows)
    dead_pairs = sum(r["true_protein_dead"] for r in rows)
    print(f"\nwrote {len(rows)} pairs -> {args.out}")
    print(f"  proteins {args.n_proteins} ({sum(m['dead'] for m in prot_meta)} dead) | "
          f"aptamers {args.n_aptamers} in {args.n_families} families | plates {n_plates}")
    print(f"  censored rows        : {cens} ({100*cens/len(rows):.1f}%)")
    print(f"  pairs w/ dead protein: {dead_pairs} ({100*dead_pairs/len(rows):.1f}%)  <- pure confounder")
    print(f"  brightness mean/sd   : {st.mean([r['brightness'] for r in rows]):.3f} / "
          f"{st.pstdev([r['brightness'] for r in rows]):.3f}")
    print(f"\n  *** REPLICATE CEILING: r(rep1, rep2) = {pearson(r1, r2):.4f} ***")
    print("  No model can beat this on this data. Put it on a slide as a horizontal line.")
    print("\nNext:")
    print("  - drop true_* columns before training")
    print("  - build unseen-pair / unseen-aptamer / unseen-protein splits (cluster by family!)")
    print("  - check whether `plate` predicts brightness on its own -> it does, by construction")


if __name__ == "__main__":
    main()
