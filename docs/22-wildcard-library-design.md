# 20 — Where the wildcards go

The organisers ordered a **4⁸ = 65,536** library, eight wildcards distributed, and said they based
it on Katz et al. This is what the paper actually prescribes, what it does not, and what 4⁸ folds
into. Numbers reproduce with `python scripts/wildcard_design.py`.

## What the paper actually says about choosing positions

The paper has no wildcard library. It has a *method for deciding which positions carry
information*, and that method is explicit in the Fig. 3d legend:

> the predicted change in responsiveness … for every single-nucleotide mutation (SNP) in **the
> loop or the bulge region**, and every **di-nucleotide mutation (DNP) preserving stem structure**
> in the stem regions

So:

| region | how the paper perturbs it | why |
|---|---|---|
| loop, bulge | single-nucleotide mutations | unpaired — one position moves independently |
| stems | **pairs only, pairing preserved** | a single stem mutation melts the helix, so you would be measuring folding, not binding |

The structural axes — upper-stem length, loop length, bulge size — are not randomised at all.
They are explored by *designing* structures and predicting them (Fig. 4b, 4c).

**This does not translate into stem wildcards.** A `*` in an ordered oligo is an independent
position; it cannot express "and make the partner complementary". There is no way to order the
paper's DNP design as a wildcard string.

## The capacity problem

`arny.anatomy.contexts` on each wild type, counting positions the paper would mutate as SNPs:

| backbone | loop | bulge | unpaired total | 8 wildcards fit? |
|---|---:|---:|---:|---|
| PP7 `(((((.((((......)))))))))` | 6 | 1 | **7** | no — short by 1 |
| MS2 `(((((.((....)))))))` | 4 | 1 | **5** | no — short by 3 |
| Qβ `((((.((((...))))))))` | 3 | 1 | **4** | no — short by 4 |

Eight independent wildcards do not fit the unpaired region of **any** of the three wild types. The
only way to place them without spending some on paired positions is to lengthen the loop — legal
for PCP (tolerates 5–8 nt), illegal for MCP (4–5 nt), and doubtful for QCP.

## What 4⁸ actually folds into

A loop is unpaired only while nothing inside it can pair with anything else, and a randomised
8-mer can pair with itself or reach into the stem. So this is measured, not assumed: enumerate all
4⁸, fold each with ViennaRNA, and ask how many land inside that protein's tolerated anatomy.

| placement | variants | inside tolerated anatomy | template |
|---|---:|---:|---|
| **PP7, 7 loop + 1 bulge** | 65,536 | **80.8 %** | `UAAGG*GUUU*******AAACCCUUA` |
| PP7, 8 loop | 65,536 | 78.8 % | `UAAGGAGUUU********AAACCCUUA` |
| PP7, 6 loop + 2 bulge | 65,536 | 49.8 % | `UAAGG**GUUU******AAACCCUUA` |
| MS2, 5 loop + 3 bulge | 65,536 | 11.5 % | `ACAUG***GG*****CCCAUGU` |
| Qβ, 4 loop + 4 bulge | 65,536 | 7.3 % | `AUGC****AUGU****AGACAGCAU` |
| **4 stem base pairs randomised** | 65,536 | **1.5 %** | — |

Two readings matter here.

**An 8-wildcard library only makes sense on the PP7 backbone.** On MS2 and Qβ, eight randomised
positions push 89–93 % of the library outside the window the protein can bind, because their
tolerated windows are narrow — MCP needs *exactly* a 2 bp upper stem and a 4–5 nt loop.

**Randomising stem pairs would have been a catastrophe.** 1.5 % in-window, 0.8 % folding exactly as
intended: ~98 % of a €65k order spent on melted hairpins, measuring a quantity (`mfe`) that
already reaches ρ = −0.31 on its own and costs nothing.

**The 19 % that falls outside PP7's window is not waste.** Of the 8-loop design, 53.6 % keeps the
8 nt loop, 24.9 % collapses to 6 nt and 15.7 % to 4 nt — the loop partially self-pairs and extends
the upper stem. That is an unplanned scan across loop length 3–8 and upper stem 4–6 bp, which are
precisely the axes Fig. 4b says decide specificity. The library covers more structure space than
its specification asks for; it just does not know it, so the *analysis* has to recover the realised
anatomy per variant rather than trusting the ordered template. `arny.anatomy` does that.

## The recommendation

Sized to each protein's own capacity, the complete unpaired space is tiny:

| sub-library | wildcards | variants | inside window |
|---|---:|---:|---:|
| PP7, 7 loop + 1 bulge | 8 | 65,536 | 80.8 % |
| MS2, 4 loop + 1 bulge | 5 | 1,024 | 75.0 % |
| Qβ, 3 loop + 1 bulge | 4 | 256 | 77.0 % |
| **total** | | **66,816** | |

That is **+1,280 variants, 2 % over the 65,536 already ordered** — about **€620** at the quoted
marginal rate of €0.4835 (see [21-assay-cost-model.md](21-assay-cost-model.md)). For that, MS2's
and Qβ's unpaired sequence space is enumerated *exhaustively* rather than sampled, which is the
thing a one-protein PP7 library cannot give at any size: the orthogonality map needs all three.

If the order is already placed and cannot change, the analysis consequence stands on its own —
recover each variant's realised anatomy by folding it, do not assume the ordered template.

## Caveats that belong next to these numbers

1. **MFE fold only**, via `RNA.fold` — the same basis as the shipped `structure` column and the
   paper's own RNAfold use. Ensemble diversity is not considered, and a sequence with the right
   MFE but a floppy ensemble may behave unlike one with a firm fold.
2. **Inside the tolerated anatomy is necessary, not sufficient.** Sequence still decides: PCP wants
   a 3–4 nt U/A segment in the loop, MCP a conserved loop signature.
3. **The Qβ window is our reading, not the paper's.** The paper says "between the two" and the
   dataset README deliberately declines to state a range. We used upper stem 3–5 bp, loop 3–5 nt,
   bulge 1–2 nt. Qβ rows are the least trustworthy in every table above.
4. **Wobble pairs count.** The 1.5 % stem figure comes from folding, which allows GU; a
   Watson-Crick-only count gives 0.4 %.
