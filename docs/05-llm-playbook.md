> **⚠️ SUPERSEDED 2026-12-01.** Written before the problem statement was released, from the
> teaser page. The label is `rscore` and is **positive** with binding, not `brightness` inverse to
> it. The authority is `sources/data_set/README.md`. Read this doc for strategy, not for facts.

# 05 — How OpenAI and Anthropic beat specialist ML, and how to re-do it for RNA

This answers the question "they opposed the standard ML approach by using the latest LLMs and got
better results — how did they do it?" The short answer is that **the two labs did completely
different things**, and only one of them is reproducible by you in a weekend. Details below are from
the primary sources (Anthropic's technical report and dataset release; OpenAI's own post), not from
press coverage.

## 1. OpenAI × Retro Biosciences — "GPT-4b micro" (Jan + Aug 2025)

**What it is:** a small model **initialised from GPT-4o** and then trained on protein sequences,
biological text, and **tokenised 3-D structure data**. So: a domain-adapted LLM, not an agent.

**What they did with it:** redesigned **SOX2** and **KLF4** (two Yamanaka reprogramming factors),
producing variants branded RetroSOX and RetroKLF.

**Reported results:** >50× increase in pluripotency-marker expression; >30% of designed SOX2 variants
beat wild-type in initial screens, ~half of KLF4 variants likewise; >85% of cells from older adult
donor mesenchymal stromal cells activated endogenous pluripotency genes within 12 days.

**Why it is not your template:**
- The model **is not released** — no weights, no sequences, no API.
- Results are **company announcements from initial screens**, not peer-reviewed.
- The method *is* "train a big model on biological sequences", which is the standard ML approach with
  a better initialisation. It does not actually oppose it.
- Reproducing it needs a GPT-4o-class base model and a training run. Out of scope.

**The one transferable idea:** initialising from a *general* model that has read the literature, then
adapting to sequences, beat purpose-built protein models. If you have Claude credits and a small
dataset, the analogous cheap move is to let an LLM supply *priors and hypotheses* (which motifs,
which positions, which structural constraints matter) that you then encode as features — rather than
hoping it predicts numbers directly. LLMs are bad at regressing on sequences and good at reasoning
about what features to build.

## 2. Anthropic × Adaptyv Bio / Twist — Claude as a design campaign operator (Aug 2026)

**This one is your template.** It is fully documented, the prompts are public, and the key insight is
architectural, not model-level.

### The headline

Claude was given no protein-specific model of its own. It was given **an expert protocol prompt, a
GPU account, and the open-source toolchain the field already uses**, and told to run a binder design
campaign autonomously. Results, wet-lab validated by two blinded CROs:

- 1,320 designs tested, **354 binders, 26.8% hit rate** (typical published campaigns: 10–15%).
- Binders against **14 of 15 targets**; 95% of designs expressed.
- Single-target mode hit rate **35.1%**; multi-target 26.7% (Mythos Preview) / 22.6% (Opus 4.8).
- Beat **5 of 6** competition winners on affinity. RBX1: 40% hit rate vs 3.7% for competition
  entrants, and best affinity 3.9 nM vs the winner's 25.7 nM. 15-PGDH: 33.4 nM vs 1.7 µM.
- TREM2: 80% hit rate vs 38.3% in Adaptyv's own competition.

### The actual mechanism — this is the part that matters

**a) One frozen protocol prompt, ~16,000 words, loaded as the *system prompt* of every agent,**
plus a one-line kickoff message. Its anatomy (published as a figure, 15 blocks):

| Block group | Share | Contents |
|---|---|---|
| **Science & tooling** | 34.2% | target dossiers, epitope selection, design tools & strategy, **pre-scoring filters**, the ranking score, in-silico optimization, the 30-design deliverable |
| **Orchestration & verification** | 34.7% | sub-agent delegation, **clock discipline**, verification and ranking rules |
| **Operations** | 31.1% | compute budget + a **pacing governor**, reporting |

**Two-thirds of the prompt is not science.** It is how to pace a fixed GPU budget against a wall
clock, how to run a two-layer team of sub-agents, how to verify a result before believing it, and
when to report. Anthropic says those sections "were iterated over test campaigns until Claude
reliably sustained 24- to 48-hour campaigns and used the full budget as intended." **That is the
finding.** The science was known; the scaffolding was the invention.

**b) Nothing was pre-installed.** "No design or prediction tool was pre-installed; the prompt has
Claude build each one from its public repository into a container image and validate it in the first
hour." GPUs were serverless via **Modal**. Budget: **$50k / 48 h** multi-target, **$10k / 24 h**
single-target.

**c) Full autonomy after launch.** "We provided no additional scientific, technical, or operational
guidance after we initiated the campaigns." Humans only approved access prompts, fixed
infrastructure, and ordered DNA. Opus 4.8 at maximum thinking effort; Mythos Preview at high.

**d) Diversity was mandated, selection was delegated.** The prompt *required* ≥50 backbones per
target from **each of seven designated structure-generation methods**; beyond that Claude chose.
Tools that actually contributed ordered designs: PXDesign (358), RFdiffusion3 (267), Genie 3 (185),
FreeBindCraft (135), BoltzGen (134), RFdiffusion (118), Proteina-Complexa (100), FoldCraft (14),
BoltzDesign1 (2), Protein Hunter (2). Sequence design: SolubleMPNN (1,133), SolubleCaliby (111),
ProteinMPNN (21). Plausibility via **ESMC log-likelihoods**; secondary structure via DSSP.

**e) The ranking score is the quiet hero.** A **per-target z-score ensemble of three co-folding
predictors** — ESMFold2, ESMFold2-Fast, Protenix v2 — scored by **ipSAEmin** (max over 5 seeds),
plus self-consistency DockQ as three more z-scored terms, **weighted 4:1 in favour of ipSAEmin**.

Measured on the Overath benchmark (3,532 designs, 13 targets, 391 confirmed binders), macro-AP:

| Filter | macro-AP |
|---|---|
| AlphaFold3 (previous best reported) | 0.55 |
| ESMFold2 | 0.61 |
| ESMFold2-Fast | 0.62 |
| **z-score ensemble of the three** | **0.66** |
| sc-DockQ alone | 0.45 |

One seed per model during screening, five seeds for final ranking. In-silico optimization used
partial diffusion with sequence redesign, inverse-folding resampling, predict-and-redesign cycling
against a co-folding model, and point mutagenesis. Novelty screens: MMseqs2 vs UniRef90 + published
binders; TM-align and Foldseek structurally. **AlphaFold3 weights, Rosetta/PyRosetta and ESM3 were
excluded on license grounds** — a detail worth copying.

### Honest limitations (quote these; it builds credibility)

- **Open-loop.** Claude designed, the lab tested, and **no results were fed back**. No learning loop.
- MBP: 0 binders from 90 designs. BBF-14 (a de-novo β-barrel): only 3, all µM. Mature GDF-8 aggregated
  and was excluded.
- Claude is **not a protein model**. It orchestrated specialist models. Specialist tools still carry
  the structural accuracy.
- Hit rates are self-reported initial read-outs pending fuller characterisation.
- Protein design is dual-use and is not available in general-access models.

### ⚠️ The nucleic-acid result, which concerns us directly

One of the 16 targets was **SpCas9, assayed as the sgRNA-loaded ribonucleoprotein** — the only
RNA-containing target. Findings:

- AlphaFold-Multimer **does not model nucleic acids** and could not be run on it at all.
- "Scores for SpCas9 … are near zero because most co-folds do not resolve their target constructs
  (the sgRNA-loaded …)". **The ranking score — the thing that made the whole campaign work — largely
  failed on the RNA-containing target.**
- It still worked: one SpCas9 binder, a **Proteina-Complexa** design, bound at a few nM.

**Implication for InterfaceHack: do not assume the Anthropic recipe transfers wholesale to RNA. The
confidence-based filtering layer is its engine, and that layer is documented as weak on RNA. Transfer
the *architecture* (protocol prompt + orchestration + ensemble filtering), and substitute a filter
that works on your data — which, conveniently, you will have: a model trained on the organizers'
actual measurements.**

## 3. The transfer plan: an RNA-side campaign

Map each piece of the Anthropic recipe onto this hackathon:

| Anthropic (protein binders) | You (RNA–protein) |
|---|---|
| Target = protein surface | Target = the organizers' protein |
| Design space = 50–120 aa miniproteins | Design space = ~80 nt RNA |
| Generators = RFdiffusion3, BindCraft, Genie 3, BoltzGen… | Generators = motif-guided sampling, RNA-LM constrained generation, directed evolution under your oracle, ProRB-style decoder (if ever weights), structure-constrained sampling via bpfold/ufold |
| Sequence designer = SolubleMPNN | Sampler conditioned on secondary-structure template |
| Plausibility = ESMC log-likelihood | Plausibility = **RNA-LM log-likelihood** (rnafm / rnaernie) — direct analogue, cheap, and a genuinely good filter |
| Ranking filter = z-ensemble of 3 co-folders by ipSAEmin | **z-ensemble of your trained predictors** (M0/M1/M3/M4) + RNA-LM likelihood + secondary-structure accessibility. Far better grounded than co-folding, because it's trained on the real assay. |
| Novelty screen = MMseqs2 vs UniRef90 | Novelty = Hamming/edit distance + cluster distance to the training library; **trust-region flag** |
| 7 mandated generators × ≥50 backbones | ≥3 mandated samplers × ≥200 candidates each, for diversity by construction |
| Deliverable = 30 designs per target | Deliverable = **one 96-well plate**: ~80 candidates + positive/negative controls + uncertainty probes |
| $50k GPU on Modal | AWS credits / Colab (see `07-compute.md`) |
| Open-loop | **Close the loop if the event has a design round** — this is where you can beat their design, not just copy it |

### Concretely, what to do with your Claude credits

1. **Write your own protocol prompt before Dec 1.** Not during. This is the deliverable nobody else
   will have, and it's free to prepare. Sections, mirroring the published anatomy: objective and
   deliverable · the data dossier (fill in on the day) · feature families to try, in order ·
   leakage-split rules · the ranking score definition · the trust-region rule · sub-agent delegation ·
   clock discipline with named checkpoints against your real ~20 hours · verification rules ("never
   report a number you have not recomputed on the held-out split") · reporting format. Draft it as
   `prompts/protocol.md`. Target 2,000–4,000 words — you have 20 hours, not 48, so a 16,000-word
   prompt is overkill.
2. **Give Claude Code the repo, the data, and a GPU**, and let it run the M0→M6 ladder as sub-agents
   while you and the biologist do data interpretation and the design panel. Mandate diversity
   (every model in the ladder must be run and logged) rather than letting it chase one architecture.
3. **Use the LLM where LLMs are strong:** reading the assay protocol and telling you what the
   negatives mean; proposing feature families from the literature on your specific protein family;
   writing the leakage-split code; writing the ablation table; drafting the slide deck. Not for
   regressing scores from sequence.
4. **Steal the verification discipline.** The genuinely novel part of their result is
   "iterated until the agent used its full budget as intended, then froze the prompt". A pacing
   governor and explicit verification rules are worth more than a cleverer model.

## 4. The honest framing for your presentation

> "Anthropic's protein-binder campaign showed that a general model orchestrating open specialist tools
> under an expert protocol can beat specialist pipelines — but their own data shows the confidence-based
> filter that drives it degrades on RNA-containing complexes. We transplanted the architecture to
> RNA–protein binding and replaced the structural filter with a predictor trained on the
> organizers' assay, then used it to design a testable plate."

That is a real, defensible claim, it uses the sponsors' own published science, and it does not require
you to out-model anyone.

## 5. Sources

- [Claude accelerates protein design (Anthropic, Aug 2026)](https://www.anthropic.com/research/Claude-accelerates-protein-design) — and its technical report PDF, from which the prompt anatomy, tool counts, ranking-score definition, budgets and SpCas9 findings above are taken
- [Prompts + data release (Hugging Face, CC-BY-4.0 / MIT)](https://huggingface.co/datasets/Anthropic/claude-protein-binder-design) — `prompts/`, `data/`, `structure_and_pae/`; **read the actual protocol prompt before Dec 1**
- [Adaptyv Bio independent wet-lab case study](https://www.adaptyvbio.com/blog/anthropic-1)
- [Watch out, AlphaFold: Claude and ChatGPT's new biology skills wow scientists (Nature)](https://www.nature.com/articles/d41586-026-03836-z)
- [Claude Science outperforms experts in protein binder task (pharmaphorum)](https://pharmaphorum.com/news/claude-science-outperforms-experts-protein-binder-task)
- [Accelerating life sciences research with Retro Biosciences (OpenAI)](https://openai.com/index/accelerating-life-sciences-research-with-retro-biosciences/)
- [OpenAI develops protein design model GPT-4b micro (GIGAZINE)](https://gigazine.net/gsc_news/en/20250120-openai-gpt-4b-micro/)
- [50× pluripotency marker gains reported (BioPharmaTrend)](https://www.biopharmatrend.com/news/potential-breakthrough-in-cell-reprogramming-as-openai-and-retro-biosciences-report-50x-pluripotency-marker-expression-gains-1357/)
- [Boltz API + Claude Science integration](https://boltz.bio/boltz-claude)