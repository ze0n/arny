> **⚠️ SUPERSEDED 2026-12-01.** Written before the problem statement was released, from the
> teaser page. The label is `rscore` and is **positive** with binding, not `brightness` inverse to
> it. The authority is `sources/data_set/README.md`. Read this doc for strategy, not for facts.

# 08 — A51's motivation, and who is judging you

Q5. Two parts: what A51 wants out of this (which shapes the task), and what the five named judges
will reward (which shapes your presentation). The jury is the single most actionable piece of
information released so far.

## Part 1 — A51: what they are and what they need

### The company

| | |
|---|---|
| Positioning | "Programmable RNA logic to unlock human modularity" |
| Mission | "We are building the **RNA control layer** for biology. By programming cells to grow stable, functional microvasculature, we overcome the primary bottleneck in regenerative medicine…" |
| Founded | 2025, Paris (+ San Francisco presence) |
| **CEO & co-founder** | **Marina Katava** — PhD computational biophysics / molecular simulations (Université Paris Cité, *cum laude*, thesis on thermophilic proteins, GGMM best-thesis prize); postdoc UT Austin modelling epigenetic mark spreading; CNRS project leader modelling polymer formation incl. DNA; then **McKinsey senior associate**. Author of the LinkedIn post announcing this hackathon. |
| **CTO & co-founder** | **Viktor Wendelin Zahoransky, PhD** — biophysics, PhD ESPCI Paris '23, postdoc Sorbonne 2023–24, Entrepreneur First Founder in Residence. **He is also a judge.** |
| Platform name | **"ADA", an "intelligent molecular programming engine"** (Hello Tomorrow Deep Tech Pioneer, selected from 4,800+ applicants) |
| Backing | Entrepreneurs First; Boost VC BioResidency; Station F Future 40 (2025) + Female Founders Fellowship; i-Lab 2025 Innovation Award; Agoranov; PC'UP/ESPCI at Institut Pierre-Gilles de Gennes. Aggregators report a seed round (PitchBook dates one to 12 Mar 2025; Tracxn shows ~$250K total, unverified and conflicting with Crunchbase). **Treat the amount as unknown.** |
| Pipeline / publications | **None public.** Platform-stage, pre-pipeline, no preprints, no job postings found. |

> Note on a name you may see: **Félix Raimundo, PhD** appears on A51's news page as a co-speaker at a
> Bits-in-Bio event titled "RNA Therapeutics with A51 **and Tycho Bio**", and other sources list him
> as CEO/co-founder of **Tycho Bio** (ex-Institut Curie + Google Brain, PhD under Jean-Philippe Vert
> and Céline Vallot, single-cell ML). He is most likely Tycho Bio, not A51. Don't congratulate him on
> A51.

### What this means for the hackathon task

**1. The dataset is their core bottleneck, handed to you directly.** Aptamer × protein pairs scored by
an autorepressor-circuit brightness readout *is* the ADA engine's training data. They are not running a
toy exercise — they are crowdsourcing modelling ideas for the exact problem their company is built on.
Marina's Earth-mass arithmetic is the honest business case: they cannot enumerate the space, so the
company's viability depends on a model that generalizes.

**2. They need generalization to *new proteins*, not a better fit.** A51's product is a *programmable*
control layer — meaning an arbitrary protein input wired to an arbitrary RNA switch. A model that only
interpolates within known proteins is commercially worthless to them. This is why "generalization" is a
judging criterion and why they withheld the splits. **The unseen-protein axis is the one they care
about most, and it's the one most teams will fumble.**

**3. The founders are physics-simulation people, not deep-learning natives.** Both CEO and CTO are
biophysics PhDs. Read Marina's post again: she describes starting in FORTRAN 77, moving through C/C++/
Python/R, loving "building a world out of equations", and then publicly conceding that "writing
beautiful equations with physically interpretable parameters simply does not matter as much", that there
are now "billions of parameters, none of them makes sense, but the entire thing does work", and that
"progress is often messy and ugly."

That is a precise statement of taste, and it cuts two ways:
- She will **not** penalise a black-box model for being uninterpretable. Don't over-apologise for it.
- But she is a rigour person who has spent a career on validation of simulations. **A sloppy split, an
  uncontrolled comparison, or a leaderboard number presented as generalization will be seen
  instantly.** Rigour is where you win or lose with her.
- The emotional register of her post is "a small motivated group can move mountains with the right
  infrastructure". An ambitious, clearly-reasoned attempt will be received better than a safe one.

**4. It is a recruiting funnel.** Pre-pipeline startup, competitive selection ("massive number of
applications", "small group"), on-site founders, five judges for a two-day event, Paris + SF. If you
want an entry into BioAI — your stated goal — this event is a two-day working interview with the CEO
*and* CTO in the room. Behave accordingly: be the person who found the subtle problem in the data.

**5. "Autorepressor" tells you the biology they care about.** An autorepressor is a
negative-feedback circuit: the output represses its own production. A51 is building RNA-protein
switches as *control elements*, which is why the readout is a circuit response rather than a binding
constant. Expect them to be interested in anything you can say about **dynamic range, switching
behaviour, and failure modes** — not just ranking.

## Part 2 — The jury, and what each one rewards

Five judges, announced one week out. This is an unusually domain-matched panel.

### ⭐ Andrea Di Gioacchino — Head of Data and AI, Phagos

**The most important name on the list.** He is a co-author of what is essentially the canonical
methods work for this exact data type:

1. **"Generative and interpretable machine learning for aptamer design and analysis of in vitro
   sequence selection"** — Di Gioacchino, Procyk, Molari, Schreck, Zhou, Liu, Monasson, Cocco, Šulc.
   bioRxiv 2022 → PLOS Computational Biology. Trains **Restricted Boltzmann Machines** on sequence
   ensembles from **SELEX** experiments (thrombin aptamers) to estimate sequence fitness; the RBM works
   as **both classifier and generator**; **duplicate copies of the same aptamer are excluded during
   training**.
2. **"Designing molecular RNA switches with Restricted Boltzmann Machines"** — Fernandez-de-Cossio-Diaz,
   Hardouin, Lyonnet du Moutier, Di Gioacchino, Marchand, Ponty, Sargueil, Monasson, Cocco.
   **Nature Communications 2025.** De novo design of **riboswitch-like aptamers** — the aptamer domain
   of SAM-I riboswitches — using RBM generative models.

He comes from the Monasson/Cocco statistical-physics-of-sequences school at ENS Paris. So:

- **He will read your validation protocol first.** Duplicate handling, selection-induced sequence
  correlations, and clustered splits are his home territory. Get them right and say so explicitly.
- **Energy-based / interpretable generative models are a known-good answer here**, and he will
  recognise a good one. An RBM or a simple energy-based model on the aptamer side, used as *both* a
  scorer and a generator, is directly in the lineage of his work — and is cheap to implement.
- "**Generative and interpretable**" maps onto the rubric's "originality" and "insight". A model whose
  learned weights you can *show* — motif logos, position couplings, a low-dimensional latent — will
  land much better with him than one more fine-tuned transformer.
- **Read both papers before Dec 1.** They are the methodological yardstick in the room.

### Marc Baaden — Computational chemist, Senior PI, CNRS

Molecular visualisation and physics-based simulation; author of **UnityMol**, and he is bringing **VR
molecular tech** to the event (participants can interact with molecules in VR). Laboratoire de
Biochimie Théorique lineage.

- He will care about **structure and physics**, and about whether you understand what a predicted
  complex does and does not tell you.
- He is the reason the **VR angle is worth 30 minutes**: produce one predicted aptamer–protein complex
  for your best designed pair and ask to load it into his setup. The judge who built the tool is in
  the room.
- He will also be the quickest to catch "a co-folding confidence score is not a binding probability".
  Say that caveat yourself, first.

### Dina Zielinski — Principal Scientist (Computational Biology), WhiteLab Genomics

Bench scientist *and* bioinformatician. Background spans human genetics and genomics — "decoding
mutations in cancer and rare diseases to encoding digital data in DNA" — with prior positions at
Whitehead Institute/MIT, the New York Genome Center with Columbia, and Inserm. Best known publicly for
**DNA data storage** work. WhiteLab Genomics does AI for gene and cell therapy.

- The **wet-lab-plus-code** profile: she will probe whether your model respects how the data was
  actually generated — replicates, batch effects, what a measurement means.
- Also a well-known science communicator (TED Radio Hour). **Clarity of explanation counts.** A clean,
  honest story beats a dense one.

### Katia G. — Solutions Architect, AWS

- Infrastructure and reproducibility. **One-command repro, sensible use of the provided AWS compute,
  a clean repo.** Cheap points that most hackathon teams drop.
- If you use the provided GPU instances well and can say what you ran where and what it cost, that's
  her criterion satisfied.

### Viktor Wendelin Zahoransky — CTO & co-founder, A51

- Biophysics PhD; the person who will actually have to use anything you produce.
- He will ask: **does this generalize to a protein we have not measured?** and **what would you tell us
  to run next?** → the 96-well design panel in `03-strategy.md` §3 is aimed squarely at him.
- He also knows the dataset's warts better than you do. **Do not oversell.** If you found something
  odd in the data, tell him — being the team that found the artefact is a better outcome than being
  the team with the best RMSE.

## Part 3 — What this jury implies, concretely

Composition: **2 of 5 are statistical-physics/simulation people** (Di Gioacchino, Baaden), one is a
wet-lab + comp-bio hybrid (Zielinski), one is infrastructure (Katia G.), one is the customer
(Zahoransky). Nobody on this panel is a pure deep-learning benchmark-chaser.

**Re-weight the plan accordingly:**

| Up | Down |
|---|---|
| Split design and the generalization matrix (3 of 5 judges will interrogate it) | Leaderboard score — not a listed criterion |
| Interpretable / generative models: RBM, energy-based, motif couplings, latent structure | One more fine-tuned transformer with no story |
| Explicit treatment of the circuit readout: censoring, saturation, confounders | Treating brightness as a clean affinity |
| Deduplication and selection-bias hygiene, stated out loud | Silent preprocessing |
| One predicted complex, visualised, ideally in Baaden's VR | A heavy structure pipeline on the critical path |
| "What to run next" — the design panel | "Here are our top 100 scores" |
| A clean repo + one-command repro | An undocumented notebook |
| Naming your own result's limitations | Overclaiming |

**Suggested headline claim**, matching all four rubric terms:

> "Brightness is a circuit readout, not an affinity — so we modelled it as one, and we measured
> generalization along three axes instead of one. Performance drops from *X* on unseen pairs to *Y* on
> unseen proteins; here is the interpretable model that shows why, and here are 96 pairs we would test
> next."

## Sources

- [A51 homepage](https://a51tx.com/) · [hackathon](https://a51tx.com/hackathon/) · [resources](https://a51tx.com/hackathon/resources) · [news](https://a51tx.com/news/)
- [Marina Katava — Google Scholar](https://scholar.google.com/citations?user=sQewXPIAAAAJ&hl=en) · [personal site](https://www.marinakatava.com/) · [Station F Female Founders 2025](https://stationf.co/news/fff-2025)
- [A51 on Entrepreneur First](https://www.joinef.com/companies/a51/) · [Deep Tech Week](https://www.deep-tech-week.com/organizations/a51) · [ESPCI news (Zahoransky PhD '23, Katava)](https://espci.org/news/13073085)
- [Tracxn A51 profile](https://tracxn.com/d/companies/a51/__hiHAtDoUBdnVWjOSgljjHKAMloOUPvIHhG0XUXH3dTs) · [PitchBook](https://pitchbook.com/profiles/company/1083573-37) · [Crunchbase](https://www.crunchbase.com/organization/a51)
- **Di Gioacchino — read these:** [Generative and interpretable ML for aptamer design (bioRxiv PDF)](https://www.biorxiv.org/content/10.1101/2022.03.12.484094v1.full.pdf) · [Designing molecular RNA switches with RBMs (Nature Comms 2025)](https://www.nature.com/articles/s41467-025-66265-y) · [its preprint](https://www.biorxiv.org/content/10.1101/2023.05.10.540155v3.full)
- [Félix Raimundo — Google Scholar](https://scholar.google.com/citations?user=46d9IcYAAAAJ&hl=en) · [CV](https://gamazeps.github.io/cv/) (Tycho Bio, for disambiguation)