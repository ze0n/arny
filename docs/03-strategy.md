> **⚠️ SUPERSEDED 2026-12-01.** Written before the problem statement was released, from the
> teaser page. The label is `rscore` and is **positive** with binding, not `brightness` inverse to
> it. The authority is `sources/data_set/README.md`. Read this doc for strategy, not for facts.

# 03 — Strategy: what the task probably is, and what to build

This supersedes §4–§6 of `01-brief.md`. The original brief assumed a generic
many-proteins × many-RNAs interaction-prediction benchmark. Marina's announcement makes a
different shape much more likely, and the two shapes call for **different stacks**.

## 1. The task, now confirmed

From the organizers' resources page (see `02-event-facts.md` for the verbatim quotes):

> **RNA aptamer sequences paired with protein sequences**, plus the measured **brightness of an
> autorepressor circuit** built from each pair. A tight pair represses the circuit → the cell goes
> dim; a weak pair leaves it bright. Predict brightness for **pairs not in the dataset**.
> **No splits are provided — choosing them is part of the problem.**
> Judged on **originality · generalization · scientific rigor · insight**.

So: **both sides vary.** It is an aptamer × protein matrix, not a single-protein landscape. Five
consequences, in order of importance.

### 1.1 The label is a circuit output, not an affinity — and it is inverted

Brightness is a *functional, in-cell* readout of a synthetic autorepressor. Low brightness = tight
binding. That means the label is **affinity composed with a circuit transfer function**:

```
brightness  ≈  f( binding affinity , aptamer folding , protein expression & folding ,
                  circuit gain , cell state , assay noise )
```

with `f` monotone-decreasing in affinity but **saturating at both ends**. Practical consequences:

- **Censoring.** Very tight pairs all bottom out at the circuit's floor; very weak pairs all sit at
  its ceiling. Those are not equal measurements, and squared error treats them as if they were.
  Consider a monotone transform, rank-based losses, or explicit censored regression — and *say* you
  considered it. This is exactly the kind of "insight" the rubric names.
- **Confounders are biology, not noise.** A pair can be bright because the aptamer does not fold, or
  because the protein does not express, or because the circuit is out of dynamic range — none of which
  is "weak binding". Your biologist's main job is to help enumerate these and look for signatures.
- **Don't call it Kd.** Not on a slide, not in a variable name.

### 1.2 Splits are the graded problem — and the axis is RNA

> **Revised 1 Dec, from the organizers directly.** Asked which generalisation axis the jury weighs:
> they **do not think going outside the three proteins is achievable** on this data, and said the
> **RNA side is where the chance is**. They also confirmed that **bringing in more public data is
> allowed**. So the headline is the RNA ladder below. Unseen-protein drops to a time-boxed declared
> negative (§1.2b). The old three-axis matrix is kept below it for context only.

"Choosing them is part of the problem" plus "generalisation" as a criterion is as direct a hint as
organizers ever give — and they have now told us which direction to point it.

**The RNA ladder.** Six rungs, each a strictly harder question than the last, all grouped by
`aptamer_id` so the 97% row-sharing leak is closed from rung 2 on. Run *every* model on *every*
rung and plot the curve: the headline is not a number, it is **which methods survive the hard rungs
when everything ties on the easy ones**.

| # | Rung | Held out | Size (of 9,851 aptamers) | What it tests |
|---|---|---|---|---|
| 0 | random by row | nothing real | — | reference only: the inflation the organizers warn about |
| 1 | unseen site | whole `aptamer_id` | any | the honest floor |
| 2 | unseen cluster | single-linkage edit-distance clusters (≤ 3) | tunable | memorisation of near-duplicates |
| 3 | unseen design class | whole classes of the 48 | e.g. `_changeBulge`, `_loopLong_*` | unseen *kind* of perturbation |
| 4 | **unseen anatomy** | whole hairpin signatures (loop len \| stem segments \| bulge sizes) | **196 signatures; the rarest 173 = 1,951 aptamers (19.8%)** | **"RNA shapes unlike the ones provided" — criterion (ii), verbatim** |
| 5 | outer shell | by distance from the nearest wild type | train ≤ 4 mut (1,773), test ≥ 8 mut (3,827) | extrapolation away from the WT — the design regime |

Rung 4 is the one to headline. It is literally the judging criterion's wording, it is well powered,
and it is biologically legible: the dataset README's own specificity table says MS2 **requires** a
bulge, PP7 tolerates none, and loop length is read differently by each protein. Two sub-splits make
that explicit and interpretable:

- **hold out bulge class** — train on the 1-nt bulge (7,919 aptamers), test on no-bulge (1,473) and
  2-nt (416). Directly probes the MS2-needs-a-bulge / PP7-tolerates-none asymmetry.
- **hold out loop length** — train on loops 3, 4, 6 (8,678), test on 5, 7, 8, 9+ (1,124).

These are where outside information *should* pay, and where a sequence-only baseline *should* fail —
which is exactly the contrast that makes a result presentable.

#### 1.2b The original three-axis framing — kept, demoted

| Split | Question it answers | Status after 1 Dec |
|---|---|---|
| **unseen pair** | new combination of a known aptamer and known protein | subsumed by rung 1 |
| **unseen aptamer** | a new aptamer against a known protein | now the RNA ladder, rungs 1–5 |
| **unseen protein** | a known aptamer against a new protein | **demoted to a declared negative** |
| *unseen both* | fully novel pair | report only if the ladder leaves time |

Unseen-protein is still worth ≤ 90 minutes, run as a **pre-registered negative**: declare the
hypothesis and the split in a `hypotheses/` commit *before* touching the test protein, train on
{MS2, PP7} → predict Qβ (the statement's own side quest), and report it against the attenuation
ceiling of ≈ 0.87 with a CI. Note that MS2/Qβ homology makes that the *easy* direction, so also run
→ PP7 as the hard one. With n = 3 proteins a protein embedding fits a per-protein intercept and
generalises nothing; say so plainly. A well-supported negative counts fully, and the organizers have
already predicted this one — confirming it is cheap and honest, but it does not earn slide 1.

The 2026 literature says the leakage gap is where everyone's reported performance quietly lives:
both the RPI-Zero benchmark and the *J. Cheminformatics* mRNA–protein study find that near-perfect
published numbers are driven largely by protein overlap between train and test. You can demonstrate
that on A51's own data in hour three. The RPI-Zero release ships a three-way split design — borrow
its protocol and cite it.

#### 1.2c Outside data is explicitly green-lit — rank it by cost

The organizers confirmed on 1 Dec that bringing in more public data is allowed. Combined with the
problem statement's own question — *"can we enhance function prediction given an assay, drawing on
information from outside?"* — the deliverable is a **grid: ladder rungs × outside-information
sources**, with the sequence-only baseline as row zero. Sources, cheapest first:

| Source | Cost | Why it might work | Risk |
|---|---|---|---|
| ViennaRNA in-context refold (accessibility, ensemble diversity, per-base unpaired prob.) | minutes | the supplied `structure` is aptamer-only; the ribosome sees the whole 5′ leader | may just reproduce `mfe` |
| **d2 spacer context** (same library, public; confirm with orgs first) | ~1 h | same sites, second readout → auxiliary head / multi-task; also the cleanest bridging testbed (r = 0.08) | deliberately dropped by orgs — confirm |
| RNA-FM / RiNALMo embeddings | 1–3 h | outside information in the literal sense: pretrained on ncRNA corpora | 14–27 nt is far shorter than their training distribution |
| Buenrostro 2014 (129,248 MS2 sequences, in vitro) | 2–4 h | pretrain → fine-tune; the statement's own bridging quest | MS2-only; r = 0.17 is the bar to clear |
| Rfam / bpRNA structure corpora | 3–5 h | structure-aware pretraining for rung 4 (unseen anatomy) | time |
| RBNS / eCLIP generic RBP data | high | the bold, high-originality swing | almost certainly negative — but a *declared* negative counts |

Ordering principle: anything that cannot be on the grid by the end of day 1 does not go on the grid.

Also: aptamer libraries usually derive from selection, so expect **near-duplicate sequences** and
**unequal replicate counts**. Di Gioacchino's aptamer-RBM paper (one of the judges — see
`08-a51-and-jury.md`) explicitly excludes duplicate copies during training. Deduplicate, and cluster
before splitting, or your "unseen aptamer" split is a lie.

### 1.3 Both encoders are now in play

Because the protein side varies, the architecture is a genuine two-tower interaction model:

```
protein seq --[ESM-2 / ESMC, frozen]--> h_p ─┐
                                              ├─> interaction head -> brightness
aptamer seq --[RNA-FM / RNA-ERNIE, frozen]--> h_r ─┘
            + ViennaRNA structure features ──┘
```

Interaction heads worth trying, cheapest first: concatenation → MLP · bilinear / outer product ·
cross-attention between token embeddings (this is ProRB's idea, re-implementable in ~80 lines) ·
per-protein random effects if the protein count is small.

**Check the protein count first.** If there are only a handful of distinct proteins, a protein
*embedding* generalizes nothing — you are fitting a per-protein intercept. In that case be honest:
report unseen-protein performance as near-baseline and say the dataset cannot support that claim.
That honesty will score better than a fake number.

### 1.4 Aptamers make RNA structure genuinely central

Unlike generic RBP-motif tasks, **an aptamer's function *is* its fold** — a three-dimensional pocket,
not a linear motif. So ViennaRNA features stop being a nice-to-have:

- MFE, ensemble free energy, per-base unpaired probability, accessibility
- **structural ensemble diversity** — a well-behaved aptamer has one dominant fold; a floppy one has
  many. This is a strong candidate explanation for "bright despite a good motif".
- predicted stem/loop architecture (bpfold, ufold)

The ablation "does structure add over sequence, per split axis" is a complete, presentable result.

### 1.5 "Search" still means design

Marina's Earth-mass framing is about the 4^80 space of one aptamer. Learning the landscape is step
one; proposing new pairs is what A51 actually wants. See §3.

## 2. Model ladder (run in this order, stop when time runs out)

| # | Model | Cost | Why it's on the list |
|---|---|---|---|
| **M0** | k-mer counts (k=3..6) + GC + length → Ridge/CatBoost | minutes, CPU | Your honesty baseline. On mutagenesis libraries this is frequently within a few points of deep models, and if it isn't, you've learned the landscape is non-additive. **Never skip.** |
| **M1** | One-hot → small CNN (DeepBind-style, 2 conv layers) | ~10 min, 1 GPU | The workhorse for motif-driven RNA binding since 2015. Cheap, strong, interpretable via filter visualisation. |
| **M2** | ViennaRNA features: MFE, ensemble free energy, per-base unpaired probability, accessibility of each window | CPU, minutes | The one *biological* feature family with a real prior: a motif that is base-paired is not available to bind. Ablate M1 vs M1+M2 — that ablation is a presentable scientific result on its own. |
| **M3** | Frozen RNA-LM embeddings (RNA-FM / RiNALMo / ERNIE-RNA) → MLP/CatBoost | ~1 GPU-hr incl. caching | Pretrained RNA representation. Cache embeddings for every unique RNA once, then iterate on CPU. |
| **M4** | Fine-tune the RNA-LM end-to-end with a regression head | 2–4 GPU-hr | Usually the best single model if there are ≥10k labelled variants. |
| **M5** | Epistasis-aware head: pairwise-interaction terms, or attention over positions, on top of M3/M4 | 1–2 GPU-hr | Directly addresses the organizers' "combinatorial" framing. |
| **M6** | Ensemble M1+M3/M4+M0 with per-model z-scoring | free | Ensembling heterogeneous scorers is exactly what won the Anthropic campaign (see `05-llm-playbook.md`). Cheapest real gain available. |
| **M7** ⭐ | **RBM / energy-based model on the aptamer side**, used as *both* scorer and generator | 1–2 CPU-hr | **Aimed squarely at judge Andrea Di Gioacchino**, who co-authored the canonical RBM-on-SELEX-aptamers and RBM-RNA-switch-design papers. Interpretable (you can plot the weights as motif logos and position couplings) *and* generative, which hits "originality" and "insight" directly. Cheap. See `08-a51-and-jury.md`. |
| **M8** *(opt.)* | Structure features: co-fold protein+RNA with **Boltz** (not RF2NA), extract interface contacts, ipTM/ipSAE, buried surface | expensive, 10s of GPU-hr | **Probably not worth it — see `09-structure-tools.md`.** Use as an interpretability/VR artifact on ~20 pairs, not as a feature pipeline. |

**Uncertainty is not optional.** Whatever wins, wrap it in an ensemble-of-seeds or MC-dropout estimate.
Every downstream design/search idea needs calibrated uncertainty, and judges notice error bars.

## 3. The thing to build that isn't a model: an RNA designer

If Shape A holds, the submission that matches A51's own words is a **search engine over the RNA
sequence space**, with the learned model as the oracle:

1. **Mutation landscape** — single- and double-mutant scan of a parent 80-mer, heatmap of Δ(predicted
   score), uncertainty overlaid. Cheap, visual, immediately legible to a wet-lab person.
2. **Directed in-silico evolution** — iterated mutate-and-select under the oracle, with a diversity
   constraint and a hard trust-region limit (reject anything further than *d* mutations from the
   training manifold). Report the distance, always.
3. **Batch design under uncertainty** — the actually-defensible version. Propose a panel of ~96
   sequences (one plate) maximising expected binding **and** diversity **and** including negative
   controls and deliberately uncertain probes. This is active learning / Bayesian optimization, and
   it is the output a protein engineer can take to a bench on Monday. Your teammate's background
   (engineered binders, assay design) makes them the right person to specify the plate.
4. **Honesty layer** — every designed sequence ships with: predicted score, model uncertainty,
   distance to nearest training sequence, and a flag for "outside trust region". Optimizing hard
   against a learned oracle finds the oracle's bugs; saying so out loud, with the guardrail
   implemented, reads as competence rather than weakness.

Idea 3 + 4 together is, in my view, the strongest 20-hour project available: it is novel relative to
a leaderboard chase, it is scientifically sound, it exercises the biologist, and it demos well.

## 4. VR angle (cheap differentiator)

Marc Baaden (CNRS, author of **UnityMol**) will be on site with VR molecular visualisation. If you
produce even one predicted protein–RNA complex (Boltz-2 / RF3) for your best designed sequence, you
can almost certainly get it loaded into his VR setup. Cost: one PDB/mmCIF file and a conversation.
Payoff: the only team whose result the jury can *walk inside*. Treat it as a 30-minute stretch task
on day 2 afternoon, never as a dependency.

## 5. Standing warnings

- **Do not claim a structure predictor's confidence is a binding probability.** Boltz-2/RF3 will
  return a confident-looking complex for a non-binder. Anthropic's own campaign hit exactly this wall:
  on their one nucleic-acid-containing target (SpCas9 + sgRNA), "most co-folds do not resolve their
  target constructs" and the confidence scores went to ~zero — i.e. **co-folding scores are at their
  weakest precisely on RNA-containing complexes**. Plan accordingly: structure is a side dish.
- **Do not let a model score stand in for an affinity.** Label units are assay units until proven
  otherwise.
- **Do not present a random-split number as generalisation.** Report the leakage-controlled split
  alongside the official metric, every time.
- **Do not fine-tune a cross-protein interaction model if the protein is fixed.** See §1.
- A high predicted score for a designed sequence is a **hypothesis**, not a measurement. Label it as
  such on every slide.