# 19 — What the assay costs, and what that changes

**Source.** Vendor quote obtained by the team on 2026-12-02 for **one protein × many RNA
variants**, where the RNA is specified as *a string with wildcards* (e.g. `ACGU**NN*AC`). Four
price points were quoted. Everything below the first table is derived from them, not quoted.

Chart: [`assets/19-cost-model.html`](assets/19-cost-model.html) — open in a browser.

## The quote

| library size | € per datapoint |
|---:|---:|
| 5 000 | 11.00 |
| 20 000 | 3.20 |
| 100 000 | 1.00 |
| 2 000 000 | 0.51 |

## What it is, structurally

Multiply out and the shape is unmistakable:

| library size | € / datapoint | total bill, € | fixed share |
|---:|---:|---:|---:|
| 5 000 | 11.00 | 55 000 | **96.1 %** |
| 20 000 | 3.20 | 64 000 | 82.6 % |
| 100 000 | 1.00 | 100 000 | 52.9 % |
| 2 000 000 | 0.51 | 1 020 000 | 5.2 % |

Least squares on all four points:

> **total ≈ 54 000 € + 0.48 € × N**

So the quote is a fixed setup charge plus a marginal per-variant cost, and the per-datapoint price
is just `F/N + c` — a hyperbola flattening onto the 0.48 € floor.

### Is it actually linear?

Yes, as far as four points can say, and more strongly than parameter-counting suggests. The
obvious alternative with the *same* two parameters, a power law `total = a·N^b`, misses by up to
**68 %** (and a log-linear price model by 343 %, predicting a negative price at 2 M). So the linear
fit is not an artefact of having two knobs.

Better still, **exact linearity is consistent with the quote's own rounding.** Treating each
quoted price as rounded to the digits given (11 → [10.5, 11.5], 1.0 → [0.95, 1.05], …), a single
straight line passes through all four intervals. The ranges that do so:

| parameter | consistent range |
|---|---|
| fixed setup | **53 200 – 55 100 €** |
| marginal, per variant | **0.477 – 0.488 €** |

An earlier version of this file read the alternating residual signs as slight curvature. That was
wrong: the residuals are smaller than the rounding of the quoted prices, so there is nothing to
explain.

**What the four points cannot tell us.** Two things, and both matter:

1. **Behaviour below 5 000.** Extrapolating the line to N = 500 gives 106 € per datapoint, and
   nothing in the data supports that. Vendors have *minimum orders*, not continuing hyperbolas. The
   claim "there is no 96-variant product" below rests on the quoted minimum of 5 000, **not** on
   this extrapolation.
2. **Smooth versus banded.** Real quotes are often tiered — a setup fee plus a rate that itself
   steps down at volume breakpoints. Four points cannot resolve a kink. The fitted `c` is then an
   average rate over the range, not a true per-variant price.

### The banded reading, worked out

Chart: [`assets/20-tier-pricing.html`](assets/20-tier-pricing.html). Reproduce with
`python scripts/tier_pricing.py`.

If the quote is a **lookup table** — the listed price applies to the whole order once you reach
that size — then `bill = N × rate(band)`, and the bill stops being monotonic. Ordering one more
variant can cut the bill by six figures:

| | bill just below the breakpoint | bill at the breakpoint |
|---|---:|---:|
| 20,000 | €219,989 at 19,999 | **€64,000** |
| 100,000 | €319,997 at 99,999 | **€100,000** |
| 2,000,000 | €1,999,999 at 1,999,999 | **€1,020,000** |

So there are break-even sizes above which you should simply order up to the next tier:

| above … variants | order this instead |
|---:|---:|
| 5,818 | 20,000 |
| 31,250 | 100,000 |
| 1,020,000 | 2,000,000 |

Under this reading **only four library sizes are worth ordering at all** — 5,000, 20,000, 100,000,
2,000,000 — and everything between them is dominated.

**It bears directly on the library already ordered.** 65,536 sits in the 20,000–100,000 band:

| reading | bill for 65,536 | € / datapoint |
|---|---:|---:|
| smooth | €85,457 | 1.30 |
| flat rate | **€209,715** | 3.20 |

and 100,000 variants cost €100,000 flat — **€110k less than the 65,536 ordered, for 1.5× the
data.** If the quote is a lookup table, the order should have been 100,000.

A third reading, **progressive brackets** (each band charged at its own rate, like income tax), is
**ruled out by the quote itself**: it would put 20,000 variants at €103,000, i.e. €2.27 per
datapoint, not the €3.20 quoted. Only the flat-rate and smooth readings reproduce all four prices,
which is exactly why four points cannot separate them.

**This is now the first question for the vendor**, ahead of the four already listed below: *is the
quoted price a rate for the whole order at that size, or a point on a continuous curve?* The answer
is worth €110k on an order that may already be placed.

Incremental buys, taking 5 000 as the base:

| go to | extra variants | extra cost | ratio |
|---:|---:|---:|---|
| 20 000 | +15 000 | +7 253 € | 4× the data for **1.13×** the money |
| 100 000 | +95 000 | +45 937 € | 20× the data for **1.83×** the money |
| 2 000 000 | +1 995 000 | +964 667 € | 400× the data for 18.5× the money |

For reference, the Katz library we are modelling is 9 850 sites, which on this quote is
**≈ 58 700 € and 5.96 € per datapoint** for one protein (using 54 000 € + 0.48 €/variant).

## What this changes for the project

**1. The "which 96 wells do we order" question does not exist at this price list.** The smallest
quoted library is 5 000 variants, and at that size 96 % of the bill is the setup charge. There is
no 96-variant product to buy. Any active-learning or batch-selection story priced in wells is
answering a question the vendor does not sell.

That retires the framing, not the finding: the measured result that family-stratified selection
beats random by roughly 4× still holds — it just applies at **library-design** scale, where a
stratum gets hundreds of variants rather than three. And at hundreds per stratum the
single-measurement noise problem that sank the anatomy factorial (within-group sd median 3.36,
max 51.86) goes away.

**2. The real decision is where to sit on N, and the economics say "high".** Going 5 000 → 20 000
is 4× the data for 13 % more money. Refusing that trade only makes sense if you cannot *design*
15 000 more variants worth measuring — which is a modelling problem, not a budget one. So the
model's job is **to fill the library**, not to economise on measurements.

**3. It reframes what the model is for.** With marginal data at 0.48 €, a model that saves
measurements saves almost nothing. A model that decides *which* 100 000 of the ~4²⁰ possible
hairpins to put on the chip decides how much the 100 000 € buys. That is the design direction the
problem statement asks for ("design, not only prediction"), and it is where the money actually is.

**4. The budget-curve work keeps exactly one use case.** When a pooled library is not an option
for a new protein — no working construct, toxicity, or only purified protein in hand — and
measurement really is per-variant. Then, and only then, "how many labels to port the model"
is the live question.

## Open questions for the vendor

These change the conclusions and are not answerable from the quote:

1. **What does the price cover?** Oligo synthesis only, or the whole assay — cloning,
   transformation, induction series, sorting, sequencing, analysis? The 52.9 k€ fixed term is
   plausible for a full in-vivo screen and very high for synthesis alone.
2. **Is 5 000 a hard minimum,** or is there a smaller tier? If a 500-variant tier exists at a
   lower setup charge, point 1 above partly reopens.
3. **How do the wildcards bill?** A pattern with *k* wildcard positions yields 4ᵏ variants. Is N
   the number of *patterns* or of *resulting sequences*? This is the difference between a 1 000×
   cheaper and a 1 000× more expensive library, and it decides what "designing the library"
   even means — you would be choosing **which positions to randomise on which backbone**, not
   choosing sequences one by one.
4. **Per-variant read depth.** The noise floor we measured (replicate ρ = 0.757, ceiling ≈ 0.87)
   came from the published screen's depth. A cheaper tier that spreads the same reads over 2 M
   variants buys more variants and a worse label on each.

Question 3 is the one to ask first. If the library is specified as wildcard patterns, then the
anatomy decomposition in `arny.anatomy` is not only a feature set — it is the natural language for
writing the order: *"randomise the four loop positions on the MS2 backbone"* is one pattern, 256
variants, and one row of the specificity map.
