# UI — Aptamer Design Console (PoC)

Open `ui/index.html` in a browser. No build step, no server, no dependencies: one file.

## What it is for

A biologist has a protein, wants to use the model to design RNA for it, and knows the model does
not generalise to a protein it was not trained on. The console answers the two questions that
follow — *given a budget, what should we order?* and *given a quality target, what does it cost?*
— and, when the honest answer is "don't order", says that instead.

## Screens

| route | screen | what it does |
|---|---|---|
| `#/` | Experiments | the list, with the lifecycle status: draft → designed → ordered → measured |
| `#/new` | New experiment | pick the held-out protein → design and budget → order template |
| `#/exp/<id>` | Experiment | the design, the model's numbers, and a per-site prediction panel |

The two questions are not a mode switch. On the design screen there is one chart with two
draggable guides — vertical for library size, horizontal for target Spearman — and the design
table dims whatever falls outside either.

## Real and stubbed

Nothing here invents a number that we have measured. The data baked into the page comes from:

| in the page | source |
|---|---|
| hairpin anatomy of the three wild types | `src/arny/anatomy.py`, validated against the published table |
| wildcard templates and "in window" fractions | `scripts/wildcard_design.py` — full 4ᵏ enumeration, folded with ViennaRNA |
| learning curves, three arms | `scripts/design_budget.py`, 5 seeds, held-out design families |
| anatomy cells per design, and how concentrated | `scripts/design_diversity.py` — same 4ᵏ enumeration, folded, counted |
| cost, both readings | `scripts/tier_pricing.py`, `docs/21-assay-cost-model.md` |
| replicate ceiling 0.787 | 55 replicate groups |

Stubbed, and labelled as such on screen:

* **the per-sequence score** on the prediction panel is generated, not predicted. The screen
  exists to fix the contract; wiring the trained model in is backend work.
* **every "measured" result** — the wet-lab step is simulated by revealing held-out labels.

The **applicability check** beside the score is real: length against the trained range, edit
distance to that protein's wild-type site, GC content. That pairing is deliberate. The measured
generalisation gap is largest across exactly these boundaries, so a bare score with no domain
signal would be the one genuinely misleading thing this page could do.

## Why the ρ column says "ceiling"

The learning curve was measured by drawing labels from the existing library: 48 design families,
112 anatomy cells. A wildcard library sits on **one** backbone with k randomised positions.
Enumerating and folding all 4ᵏ shows how little that spans:

| design | variants | in-window cells | behaves like |
|---|---:|---:|---:|
| PP7 loop\*7 + bulge\*1 | 65,536 | 10 | **2.89** |
| PP7 loop\*8 | 65,536 | 10 | 1.78 |
| MS2 loop\*4 + bulge\*1 | 1,024 | 1 | **1.00** |
| Qβ loop\*3 + bulge\*1 | 256 | 3 | 2.58 |

"Behaves like" is the inverse Simpson index over the in-window cells — the count after
concentration is taken into account, since half the PP7 library lands in a single cell.

So reading the curve at a design's variant count treats 65,536 near-identical sequences as
65,536 diverse labels. The curve measured on a diverse sample bounds a less diverse one of the
same size from above, so the page reports **a ceiling, never a prediction**, prints the effective
cell count beside it, and warns outright when a design behaves like fewer than three cells.

This also retired two numbers: the `6+1` and `5+1` PP7 designs previously carried an estimated
80% in-window figure. Measured, both are 62.1%.

## The result the UI is built around

Across all three proteins, fine-tuning on up to 5,000 new-protein labels does not beat the
zero-shot transfer model:

| protein | zero-shot | best design in the page |
|---|---:|---:|
| PP7 | 0.303 | 0.303 |
| MS2 | 0.296 | 0.296 |
| Qβ | 0.334 | 0.356 |

So the console's verdict box usually reads *"this order is not predicted to pay for itself"*.
That is the finding, not a placeholder.

The numbers now come from the published CNN architecture on the organisers' dataset, three
seeds, evaluated on held-out design families, with zero-shot measured on exactly those rows
(`scripts/katz_baseline/stageE_split_axis.py`). An earlier version used a ridge on k-mers plus
anatomy, which put every gain at 0.000; the CNN finds a little more, so the model class does
matter — just not enough to change the verdict.

### The split axis is most of the apparent gain

The same run varied one thing: whether the N revealed rows are drawn uniformly (so training and
test rows share design families, and rows inside a family are near-identical) or whole families
are held out first. Gain at N = 2,000, measured against zero-shot **on the same test rows**:

| protein | uniform draw | families held out |
|---|---:|---:|
| PP7 | +0.034 | +0.020 |
| MS2 | +0.030 | −0.014 |
| Qβ | +0.026 | +0.022 |

Both are small. The uniform-draw column is the one a naive experiment reports, and it is roughly
double — on MS2 it is the difference between a gain and a loss. A design tool exists to propose
sequences unlike those already measured, so the right-hand column is the one it must quote.

One framing to avoid, which caught us first: comparing N = 2,000 against N = 50 rather than
against zero-shot. Fine-tuning on 50 rows *damages* the model relative to zero-shot on two of
three proteins, so that comparison counts the recovery from self-inflicted harm as a gain and
inflates it threefold.

One more thing the chart makes visible: the measured range ends at 5,000 labels and the vendor's
minimum order is 5,000 variants. Everything we can defend with data sits at or below the smallest
thing that can be bought, and every orderable size above it is extrapolation.

## Checks

```bash
node ui/selftest.mjs                # everything below, in one run

```

The self-test asserts that each wild type's anatomy sums to its sequence length, that every
template's `*` count equals its k, that the cost model reproduces the quoted points, and that no
design is ever shown promising less than zero-shot.
