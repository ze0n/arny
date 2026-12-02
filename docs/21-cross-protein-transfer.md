# Cross-protein transfer: what carries to a protein the model never saw

Run on `sm-nb5`, 32 minutes, CPU. Notebook: `notebooks/katz_transfer.ipynb`, executed in
place so every figure is in the file. Raw outputs in `results/katz_transfer/` — nine
figures, `transfer_results.xlsx` (12 sheets), `summary.txt`, and the per-run CSVs.

This tests [H29](../hypotheses/H29-leave-one-protein-out/hypothesis.md) and, along the
way, answers whether fine-tuning on a small sample of a new protein is worth buying.

## The setup

The published model has **no protein input**. Its tensor is `(50, 9)` — four one-hot RNA
sequence channels and five RNA structure channels. Protein identity is carried only by
which of the three weight files you load. So a new protein cannot be predicted zero-shot,
and the only thing that can transfer is the RNA-side representation.

Each protein takes a turn as "the new one": its labels are hidden, a model is trained on
the other two, and it is scored on the held-out protein. One fixed architecture across
all folds (MS2's published 18 kernels × 6, 20 tanh units) so the held-out protein's own
tuned hyperparameters cannot leak in. Three seeds, because upstream training is unseeded
and the run-to-run gap is real.

## The headline: protein specificity is a thin layer

| | PP7 | MS2 | Qβ |
|---|---|---|---|
| protein-blind (LOPO, never saw this protein) | 0.3924 | 0.3874 | 0.3546 |
| published, fitted on 100 % of this protein, in-sample | 0.4149 | 0.4865 | 0.4530 |
| **everything protein-specific is worth** | **+0.023** | **+0.099** | **+0.098** |

Spearman. A model that has never seen the protein ranks its hairpins almost as well as
one fitted on all of that protein's own data. Roughly 80–90 % of what the published
models predict is protein-independent — a shared "is this a good hairpin" axis — not
specificity.

This is load-bearing for the design stage. Fig. 6a selects orthogonal candidates by
differencing three model outputs, but those outputs mostly agree; the discriminating
signal is a small residual. It explains why a 1 M-sequence run yielded only 266
dual-binders, without needing any bug to explain it.

## H29 verdict

**Not falsified.** The pre-registered condition was that all three held-out proteins
score at or below the per-protein mean predictor. They do not: LOPO Spearman is 0.3924 /
0.3874 / 0.3546 against seed sd of 0.0054 / 0.0195 / 0.0120 — 20 to 70 sd above zero.

**The second, stronger claim failed.** H29 predicted transfer would be measurably easier
between MS2 and Qβ, which are homologous coat proteins, than between either and PP7.

| transfer | Spearman |
|---|---|
| MS2 → Qβ (homologous) | 0.3274 |
| Qβ → MS2 (homologous) | 0.3721 |
| mean of all transfers involving PP7 | 0.3360 |

The homologous pair is not ahead. The same thing is already visible with no model at all,
at the label level: on aptamers measured against both proteins, MS2–Qβ agree at ρ = 0.2924
while PP7–Qβ agree at ρ = 0.2979. **Coat-protein homology does not predict transferability
of RNA preference** on this data.

## How many measurements a new protein needs — and the answer is not "more"

Each held-out protein's LOPO model is the starting point, `N` of its rows are revealed,
and four adaptation modes compete. A fixed ~1500 gradient-step budget rather than fixed
epochs, so small `N` is not underfitted by the schedule; evaluation on the complement.

| mode | trainable | params |
|---|---|---|
| `probe` | final `Dense(1)` only | 21 |
| `head` | `Dense(20)` + `Dense(1)` | ~16 200 |
| `full` | everything, lr 1e-4 | ~12 600 |
| `scratch` | random init — the no-transfer control | ~12 600 |

**Pre-training is worth about 2000 measurements.** At `N = 50`, `scratch` reaches
Spearman 0.107–0.136 while the best transfer mode reaches 0.290–0.372 — a gain of +0.18
to +0.24. `scratch` only closes the gap around `N = 2000`.

**But fine-tuning adds almost nothing over the zero-data LOPO model:**

| new protein | LOPO, no new data | best at N = 2000 | gain |
|---|---|---|---|
| PP7 | 0.3924 | 0.3873 | **−0.005** |
| MS2 | 0.3874 | 0.3618 | **−0.026** |
| Qβ | 0.3546 | 0.3984 | +0.044 |

Two of three go backwards. The bottleneck is not the amount of data — it is that **the
architecture has nowhere to put protein-specific knowledge**, because there is no protein
input. Corroborating this: `probe`, with **21 trainable parameters**, is the best or
near-best mode for PP7 and MS2 at most budgets. The useful adaptation really is
low-dimensional.

## One conditioned model is not worse than three

Three constant channels carrying a protein one-hot, input `(50, 12)`, one model for all
three proteins. Both columns are in-sample, so this reads as "does conditioning cost
anything", not as held-out performance.

| | one conditioned model | three published models |
|---|---|---|
| PP7 | **0.4538** | 0.4149 |
| MS2 | 0.4378 | **0.4865** |
| Qβ | **0.5292** | 0.4530 |

It wins two of three. Conditioning costs nothing, which opens the cheap route to a fourth
protein: freeze the network and fit only that protein's embedding — on the order of ten
parameters, the regime where a few hundred lab measurements can actually identify
something. The authors' one-file-per-protein layout is the one-hot degenerate case of
exactly this.

## The MS2 trap: good ranking, below-chance binder calls

Transferred models score MS2 at Spearman +0.3874 but **AUC 0.4718 — below chance**.
Consistently: Qβ → MS2 gives 0.4608, PP7 → MS2 gives 0.4829. The bulk is ordered
correctly while the actual binders are pushed down.

The mechanism, checked against the data rather than guessed. Binders minus non-binders:

| protein | site length | base pairs | MFE |
|---|---|---|---|
| PP7 | +1.39 | +0.54 | −0.79 |
| Qβ | +0.41 | +0.29 | −0.14 |
| **MS2** | +0.41 | +0.13 | **+0.22** |

The shared axis is hairpin **stability** — longer, more paired, lower free energy. PP7
drives it hard, Qβ follows weakly, and MS2 runs the other way: its binders are *less*
stable. This matches the documented anatomy, where MS2 needs only a 2 bp upper stem and an
obligatory bulge. A protein-blind model learns "more stable is better" and therefore
anti-ranks MS2's binders.

Practical consequence: for a new protein whose binders are structurally unlike the known
ones, transfer will mislead **precisely on the binder call**, while Spearman still looks
healthy. Report AUC separately; never read ρ alone.

## Sampling strategies: the orderings invert between metrics

A preview of the acquisition-strategy question, at a fixed budget of `N = 200` with the
linear probe, using `design_class` from the hackathon release (joins 100 % on all three
proteins; restricted to `prefix == "C"`, the only context the release ships).

| strategy | PP7 ρ / AUC | MS2 ρ / AUC | Qβ ρ / AUC |
|---|---|---|---|
| `random` | **0.378** / 0.578 | **0.332** / 0.496 | **0.365** / 0.565 |
| `one_class` | 0.367 / 0.572 | 0.333 / **0.468** | 0.358 / 0.567 |
| `anatomy_spread` | 0.361 / 0.574 | 0.132 / 0.585 | 0.322 / 0.562 |
| `stratified_class` | **0.223** / **0.597** | **0.074** / **0.592** | **0.288** / **0.581** |

`stratified_class` is the **worst on Spearman and the best on AUC, on all three
proteins**, at seed sd ≈ 0.01. The inversion is systematic, not noise.

The reason: Spearman over the complement rewards matching the bulk distribution, which
the large design families dominate; stratifying deliberately moves the sample away from
the bulk. AUC rewards covering the sparse corners where binders live.

**These magnitudes are not yet trustworthy.** Evaluation here is on the complement of the
training rows, so each strategy scores against a slightly different test set. The
inversion is real; the numbers are a preview. A proper strategy study needs a fixed
evaluation set drawn once per (protein, seed), disjoint from the selection pool, and a
second grouped-by-`design_class` evaluation to separate interpolation from extrapolation.

## What this cannot tell you

- **Three proteins is three data points.** No protein representation can be *fitted* from
  three examples; it can only be imported from outside. Stage D2 shows the conditioning
  mechanism is free, not that a fourth protein's embedding is learnable.
- **Stages B, C and D2 are in-sample** for the published and conditioned models, since all
  were fitted on 100 % of their rows. They are scale references. Only D, E and F evaluate
  on unseen rows.
- **A real lab sample is not a uniform draw from this library.** Most importantly it may
  not produce `rscore` at all: `rscore` is a log-likelihood ratio defined against positive
  and negative control Gaussians over six inducer concentrations and eight sort bins. A
  Kd, a fold-repression, or a single-condition readout is a different label on a different
  scale, and fine-tuning an `rscore`-trained head on it is scale-mismatched. Fit ranks in
  that case and re-derive the binder threshold from your own controls.
- **This is selection from a fixed menu** of 9 850 designed hairpins, not generation. The
  generative version is a different and harder question.

## What follows

1. **Put the protein on the input.** Until then, extra measurements of a new protein have
   nowhere to go, and the table above shows two of three folds going backwards.
2. **Report AUC beside Spearman everywhere.** They disagree in sign of improvement on MS2.
3. **Redo the strategy comparison with a fixed, grouped evaluation set** before drawing any
   conclusion about which hairpins a lab should buy.
