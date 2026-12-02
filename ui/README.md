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
| cost, both readings | `scripts/tier_pricing.py`, `docs/19-assay-cost-model.md` |
| replicate ceiling 0.787 | 55 replicate groups |

Stubbed, and labelled as such on screen:

* **the per-sequence score** on the prediction panel is generated, not predicted. The screen
  exists to fix the contract; wiring the trained model in is backend work.
* **every "measured" result** — the wet-lab step is simulated by revealing held-out labels.

The **applicability check** beside the score is real: length against the trained range, edit
distance to that protein's wild-type site, GC content. That pairing is deliberate. The measured
generalisation gap is largest across exactly these boundaries, so a bare score with no domain
signal would be the one genuinely misleading thing this page could do.

## The result the UI is built around

Across all three proteins, fine-tuning on up to 5,000 new-protein labels does not beat the
zero-shot transfer model:

| protein | zero-shot | best design in the page |
|---|---:|---:|
| PP7 | 0.332 | 0.351 |
| MS2 | 0.271 | 0.271 |
| Qβ | 0.296 | 0.296 |

So the console's verdict box usually reads *"this order is not predicted to pay for itself"*.
That is the finding, not a placeholder. It is a statement about one model class — a ridge on
k-mers plus anatomy — and the page says so.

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
