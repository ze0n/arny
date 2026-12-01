> **⚠️ SUPERSEDED 2026-12-01.** Written before the problem statement was released, from the
> teaser page. The label is `rscore` and is **positive** with binding, not `brightness` inverse to
> it. The authority is `sources/data_set/README.md`. Read this doc for strategy, not for facts.

# 09 — RoseTTAFold2NA and friends: use them, or not?

Q7. Short answer: **do not use RoseTTAFold2NA. Do not pay for an API. If you do any structure work at
all, use Boltz (MIT, self-install, trivial setup) on a small subset, late, as a side experiment — and
expect it to add nothing to the score.**

Reasoning below, then the licence/logistics table, then what I'd actually do.

## 1. Why structure prediction is a poor fit for *this* task

Five independent reasons, each sufficient on its own:

1. **The label is not an affinity.** You are predicting the brightness of an autorepressor circuit in
   cells. Co-folding gives you interface geometry and a confidence score. There is no established
   mapping from either to a circuit readout, and the gap is filled with aptamer folding efficiency,
   protein expression, and circuit gain. A structure-derived feature has to earn its place against
   that noise.
2. **Anthropic's own campaign shows the method's weak point is exactly RNA.** Their one
   nucleic-acid-containing target was SpCas9 loaded with sgRNA. AlphaFold-Multimer cannot model nucleic
   acids at all and was not run on it; and in their words, scores for SpCas9 "are near zero because
   most co-folds do not resolve their target constructs." The confidence-based filter that drove their
   entire result **degraded badly on the RNA case**. See `05-llm-playbook.md`.
3. **Throughput.** Co-folding is minutes to tens of minutes per complex on a good GPU. The dataset is
   a *matrix* of aptamer × protein pairs — plausibly thousands to tens of thousands. You cannot fold
   the training set. Anything you compute covers a subset, which means you can only ever use it as a
   reranker or a qualitative illustration.
4. **2-D structure captures most of the usable signal, for free.** An aptamer's function is its fold,
   so RNA structure genuinely matters here — but **ViennaRNA** gives you MFE, ensemble free energy,
   per-base unpaired probability, accessibility and ensemble diversity in *milliseconds on a CPU*. The
   marginal information in a predicted 3-D complex, on top of that, is small and unvalidated. Spend the
   time on the structure *ensemble* features instead: a floppy aptamer with many competing folds is a
   great candidate explanation for "bright despite a good motif", and it costs nothing.
5. **RNA 3-D prediction is the weakest area of the whole field.** Protein-RNA interfaces are where
   co-folding benchmarks score lowest. FoldBench carries only **70 protein–RNA interfaces** for exactly
   this reason — the field doesn't have much to evaluate on.

**The one defensible use:** take your ~10 best and ~10 worst pairs, fold them, and show a figure
contrasting the two. That's an *interpretability* artifact and a VR demo (Marc Baaden is a judge and
built UnityMol — see `08-a51-and-jury.md`), not a feature pipeline. 30–60 minutes, day 2, after freeze.

## 2. The options, with verified licence and setup facts

| Tool | Licence | Weights | Setup cost | RNA | Verdict |
|---|---|---|---|---|---|
| **RoseTTAFold2NA** | **MIT** (© 2022 Institute for Protein Design) — commercial-friendly; weights not separately licensed, so treat as unstated | direct `wget`, ~1.1 GB, no form | ☠️ **~481 GB of sequence databases**: UniRef30 46 GB, BFD 272 GB, nt 151 GB, RNAcentral 12 GB, Rfam 300 MB, plus pdb100 | `R:` RNA, `D:` DNA, `PR:` paired protein/RNA MSAs | **NO.** The database download alone exceeds the whole event. Only viable if you supply MSAs from elsewhere, which is its own project. |
| **RoseTTAFold3 / `RosettaCommons/foundry`** | **BSD-3-Clause**, and notably: "This copyright and license covers **both the source code and model weights**" | direct `wget` of `rf3_foundry_01_24_latest_remapped.ckpt`, **no gate, no request form** | `pip install rc-foundry[rf3]`; MSAs **optional** but **no on-the-fly MSA computation** — you must supply `.a3m`/`.fasta` yourself | accepts nucleic acids; no RNA-specific benchmarks given | **Acceptable but second choice.** Cleanest licence of the lot. The MSA requirement is the friction. Note `cuEquivariance` extra is Linux-only. |
| **Boltz / Boltz-2** | **MIT**, code *and* weights, explicitly "freely available for both academic and commercial uses" | **auto-downloads** to `~/.boltz` on first run | `pip install boltz[cuda] -U`. Protein MSAs via `--use_msa_server` (ColabFold) or your own `.a3m`; **RNA chains need no MSA** | RNA entries take a plain `sequence`, no MSA field | ✅ **Use this if you use anything.** Lowest setup cost by a wide margin, best licence story, folds RNA from sequence alone. |
| **NeuroSnap `/service/RoseTTAFold2`** | Service ToS | n/a | zero setup | ❌ **NONE** | ❌ **Wrong tool.** This is **RoseTTAFold2, protein-only** — "Accurately predict protein and multimer / complex structures", citing the 2023 RF2 preprint (`10.1101/2023.05.24.542179`). Nucleic acids are not mentioned anywhere on the page. **RF2 ≠ RF2NA**; NeuroSnap does **not** offer RoseTTAFold2NA at all. You cannot submit an RNA chain. |
| **NeuroSnap, nucleic-acid-capable services** | Service ToS | n/a | zero setup | varies | The ones whose descriptions actually claim nucleic acids: **OpenDDE** ("all-atom co-folding model for proteins, nucleic acids, ligands, and ions"), **Protenix**, **OpenFold3**, **ESMFold2** ("proteins, nucleic acids, ligands, and complexes"), **RoseTTAFold All-Atom**, **LightDock** ("docking of proteins with protein, RNA, or DNA partners"), plus **RoseTTAFold3**. Still ❌ for this event — see §3. |

### Why not RoseTTAFold2NA, concretely

Its licence is fine (MIT). The problem is purely operational: **481 GB** of UniRef30 + BFD + nt +
RNAcentral + Rfam. On venue wifi that is not a download, it is a hostage situation. Even at home it is
an overnight-plus job and most of a disk. It is a 2022-era pipeline and RF3/Boltz supersede it.
Dismiss it and move on.

### ⚠️ If you were looking at NeuroSnap's RoseTTAFold2 service specifically

**That service is protein-only and cannot do this task.** The naming is a genuine trap:

| Model | Nucleic acids? |
|---|---|
| **RoseTTAFold2 (RF2)** | ❌ protein only |
| **RoseTTAFold2NA** | ✅ the nucleic-acid version — **not offered by NeuroSnap** |
| **RoseTTAFold All-Atom** | ✅ "proteins, nucleotides, ligands, metal ions" — NeuroSnap *does* host this |
| **RoseTTAFold3 (RF3)** | ✅ all-atom — NeuroSnap hosts it; self-install via `RosettaCommons/foundry` |

So if the goal was "get RoseTTAFold-family protein–RNA structures without installing anything", the
service to look at is **RoseTTAFold All-Atom** or **RoseTTAFold3**, not RoseTTAFold2. Of the hosted
options, **ESMFold2** and **Protenix** are the interesting ones, because they're two of the three
predictors in Anthropic's ranking ensemble (`05-llm-playbook.md` §2e) — and NeuroSnap also hosts
**ipSAE**, the exact scoring metric they used.

Two further notes from the catalogue: credit costs are **not readable** (the pricing and input form are
JavaScript-rendered, showing "loading…" / "calculating…"), and NeuroSnap hosts the whole **ViennaRNA
suite** as paid services (RNAfold, RNAplfold, RNAup, RNAcofold, RNAsubopt, RNAinverse…). Never pay for
those — they run locally in milliseconds. That's a good illustration of the general point: hosted
services are for the things that are genuinely hard to install, and almost nothing you need here is.

## 3. Why not the paid API, even to "save time"

You asked specifically whether to buy an API instead of installing. Three reasons not to:

1. **The data is not yours.** It is A51's proprietary experimental dataset, released to selected
   participants. Uploading a sponsor's unpublished platform data to a third-party web service is a bad
   idea regardless of that service's privacy policy, and it is the kind of thing you should not do
   without written permission. NeuroSnap's own terms treat job inputs as confidential and say they
   don't train on your data without consent — but they also license themselves to sublicense data to
   "trusted infrastructure or service providers" (Google Cloud, Runpod, Vultr, Cloudflare, MongoDB…),
   state submissions are "at your sole risk" under "reasonable efforts", and have **no clause covering
   third-party confidential data under an NDA**. If you want to use it, **ask the organizers first.**
   (And never put this data through NeuroSnap *Agent* — prompts and files go to OpenAI.)
2. **The commercial-use clause bites.** NeuroSnap: job outputs may be used commercially only if run
   under an active **Professional ($129.99/mo) or Enterprise** subscription. The free tier is **1
   credit**, explicitly "academic use only"; Standard is $13.99/mo for 14 credits; pay-as-you-go is
   $1.00/credit. A company-run hackathon on company data is arguably commercial. Paying $130 to be
   unambiguous, for a side experiment that probably adds nothing, is bad value.
3. **It doesn't actually save the time that matters.** `pip install boltz[cuda]` plus one run is ~20
   minutes including the weight download, and it gives you batch control, no credits, no rate limits
   and no parallel-job ceiling (NeuroSnap caps at 2 parallel jobs on free, 14 on Standard). The time
   sink in structure work is never installation — it is interpreting the output.

**No licence request is needed anywhere.** That part of your question has a clean answer: RF2NA is MIT,
Foundry/RF3 is BSD-3 covering weights explicitly, Boltz is MIT for code and weights. None of them
gate downloads behind a form. The AlphaFold 3 *weights* are the restricted ones — and note that
Anthropic excluded AF3 weights, Rosetta and PyRosetta from their campaign **on licence grounds**, which
is a useful precedent to cite if anyone asks why you didn't use them.

## 4. What I'd actually do

**Pre-event (20 min, at home):**
```bash
pip install boltz[cuda] -U
# one tiny protein+RNA complex to trigger the weight download and time it
```
Record seconds-per-complex and peak VRAM. If it's >10 min/complex on the hardware you'll have,
structure is out of scope and you've saved yourself a day-2 disaster. **Do not install RF2NA.**

**During the event:** nothing until the core model, the three-axis split matrix and the design panel
are done. Then, if ≥90 minutes remain:

1. Fold ~10 brightest (weak) and ~10 dimmest (tight) pairs with Boltz.
2. One figure: interface contacts / accessibility in the two groups. Honest caption — n=20,
   illustrative, not a validated feature.
3. Fold your single best *designed* pair → one mmCIF → take it to Marc Baaden for the VR demo.

**What to say about it:** "We treated structure as an interpretability and communication tool, not a
feature source, because the readout is a circuit output rather than an affinity and co-folding
confidence is known to degrade on RNA-containing complexes." That is a *better* answer to this jury
than a half-working structure pipeline, and it is the truth.

## Sources

- [RoseTTAFold2NA](https://github.com/uw-ipd/RoseTTAFold2NA) · [its LICENSE](https://github.com/uw-ipd/RoseTTAFold2NA/blob/main/LICENSE)
- [RosettaCommons/foundry (RF3, RFdiffusion3)](https://github.com/RosettaCommons/foundry) · [RF3 README](https://github.com/RosettaCommons/foundry/blob/production/models/rf3/README.md)
- [Boltz](https://github.com/jwohlwend/boltz) · [prediction docs](https://github.com/jwohlwend/boltz/blob/main/docs/prediction.md) · [Boltz-2 preprint](https://www.biorxiv.org/content/10.1101/2025.06.14.659707v1.full)
- [NeuroSnap RoseTTAFold3 service](https://neurosnap.ai/service/RoseTTAFold3) · [terms](https://neurosnap.ai/terms) · [privacy](https://neurosnap.ai/privacy) · pricing is on the homepage anchor `#pricing` (`/pricing` 404s)
- [FoldBench](https://github.com/BEAM-Labs/FoldBench) — 70 protein–RNA interfaces, for sanity-checking any co-folder
- [Anthropic protein design technical report](https://www.anthropic.com/research/Claude-accelerates-protein-design) — the SpCas9/sgRNA failure mode