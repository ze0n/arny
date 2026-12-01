> **⚠️ SUPERSEDED 2026-12-01.** Written before the problem statement was released, from the
> teaser page. The label is `rscore` and is **positive** with binding, not `brightness` inverse to
> it. The authority is `sources/data_set/README.md`. Read this doc for strategy, not for facts.

# A51 AI × Bio Hackathon — Agent Handoff / Working Brief

> ## ⚠️ REVISION NOTE — 2026-11-28, after the organizer's public announcement
>
> This brief is kept for its reasoning and its link inventory, but **three of its conclusions are now
> wrong or obsolete.** Read `02-event-facts.md` → `03-strategy.md` → `04-resources.md` first.
>
> 1. **The event is named InterfaceHack**, supported by **Claude and AWS Startups**, part of
>    **BioWeek**, with on-site mentors and **Marc Baaden's VR molecular visualisation**. Admission was
>    competitive ("a small group" selected from "a massive number of applications"). The event page is
>    `a51tx.com/hackathon/`. → `02-event-facts.md`
> 2. **§4's task hypothesis is probably the wrong shape.** The organizer frames the problem as
>    *"a combinatorially complete RNA-protein dataset for **a** protein and **an** RNA with 80
>    subunits would require synthesizing an amount of RNA heavier than planet Earth"*, and calls it a
>    **"search task"**. That points to **one protein × a large library of ~80-nt RNA variants** — an
>    RNA fitness landscape plus a design round, not a many-proteins × many-RNAs classification
>    benchmark. If the protein is fixed, the entire model shortlist in §5 (ProRB, PaRPI, CoPRA,
>    M2-PRNet, RPI-PLMGNN) contributes **nothing**, because a constant feature carries no information.
>    → `03-strategy.md` §1
> 3. **§7's central plan has no artifact.** ProRB's public release is a **55.9 kB zip of code with no
>    weights**; its README asks the user to supply "your pre-trained ProRB model weights". There is no
>    downloadable ProRB interaction checkpoint, so "fine-tune an existing RNA–protein binding model"
>    cannot be executed as written. → `04-resources.md` §0
> 4. **Timing:** §9's 48-hour plan is unrealistic. Hacking runs 12:00 Mon → ~16:30 Tue ≈ **20
>    productive hours**. → `06-execution.md`
>
> 5. **Unknown #3 in §10 is now answered.** Viktor Zahoransky (A51 CTO, and a judge) confirmed by
>    email that the hackathon "will allow for a number of approaches to be taken, including all
>    approaches you list" — i.e. prediction accuracy, innovative tools, and broader approaches are all
>    legitimate. Attendance is confirmed for both days. → `02-event-facts.md`
>
> Still accurate and worth keeping: §4's data-interrogation questions, §4's leakage warnings, §5's
> historical background, §6's product ideas, §8's AWS billing mechanics, and §10's unknowns list.

**Compiled:** 2026-11-28  
**Source:** Conversation with participant, event description and organizer email pasted by participant, publication list for prospective teammate, and uploaded `README.txt` for ProRB v2.2.  
**Purpose:** Transfer complete relevant context to coding, research, planning, and presentation agents.  
**Critical rule:** Do **not** treat hypotheses below as confirmed hackathon rules. Verify organizer communication, dataset format, rubric, compute allocation, and checkpoint availability before committing to implementation.

## 0. Executive summary

The participant is an AI/software engineer and data scientist interested in entering **BioAI**. Their prospective collaborator is an experimental (“wet-lab”) protein engineer with experience in engineered binders, hybrid proteins, cancer targeting, and molecular assays. They are considering/organizing participation in a **two-day, in-person RNA–protein binding hackathon** run by **A51** at **Agoranov in Paris on December 1–2, 2026**. The official description emphasizes predicting RNA–protein binding using an experimental dataset, mentors, compute, and AI credits. Whether judging is solely ML-prediction performance or also rewards new research tools remains **unknown**.

**Most robust project plan:** establish a trustworthy sequence-based binding-prediction baseline, investigate transfer/fine-tuning of an existing *binding-specific* model (particularly **ProRB** if pretrained joint weights and an adaptable affinity head can be obtained), test a biologically motivated feature family, and optionally demonstrate a small mutation explorer. Structural models such as **RoseTTAFold3/RF3** are exploratory sources of interface features, *not* reliable binding classifiers, and should not be critical-path dependencies.

**Date-sensitive status:** The organizer asked invitees to confirm attendance on **both December 1 and 2** by **Monday, November 23, 2026**, under threat of reallocating unconfirmed places to waitlisted applicants. **This deadline has passed as of compilation.** No message in the conversation establishes whether the participant replied, was accepted, or confirmed attendance. An agent must not assume confirmed participation.

## 1. Event identity and official-described goal

- **Name:** A51 AI × Bio Hackathon / referred to in discussions as InterfaceHack (verify exact branding).
- **Organizers:** A51; other tech companies and research labs were said to partner/support.
- **Location:** Agoranov, Paris, France; organizer description says on-site; exact venue details may require registration.
- **Dates:** **December 1–2, 2026**, both days in person.
- **Event page shared by participant:** https://luma.com/pc12oeyn
- **Organizer contact:** contact@a51tx.com
- **Subject specified in organizer email:** `A51 AI x Bio Hackathon Confirmation of Participation`
- **Organizer's description (key excerpts):**
  - “Predict the interaction that programs a cell.”
  - “Cells are sophisticated biocomputers and RNA-protein complexes are their fundamental control switches.”
  - “Predicting RNA-protein binding remains a challenge that is still largely unsolved.”
  - Teams work over two days with **an experimental dataset**, expert mentors, compute and AI credits, and creative freedom.
- **Participation:** initial event text said both individuals and teams could apply; solo applicants may form teams at event.
- **Unknown:** exact data/schema, target, benchmark, grading criteria, train/validation/test splits, labels, assay, team size, intellectual property terms, prizes, whether user/team admission is confirmed.

### A51's broader company vision (participant-provided company description)

> “We are building the RNA control layer for biology. By programming cells to grow stable, functional microvasculature, we overcome the primary bottleneck in regenerative medicine to make human modularity a reality.”

Interpretation: A51 aspires to use RNA-based control of cells, particularly formation of stable, functional microvasculature needed for tissue engineering/regenerative medicine. This is a **company mission/aspiration**, not evidence that the technology already works, and it does **not** imply that this hackathon will measure cell behavior or vascularization. Binding prediction is upstream of the long-term cell-programming vision.

## 2. Organizer email and status/action

Participant pasted an organizer email stating:

> “We are less than 2 weeks away from the big day ... confirm your participation in the hackathon on both the 1st and 2nd of December, on-site at Agoranov in Paris ... respond ... (contact@a51tx.com, Subject: A51 AI x Bio Hackathon Confirmation of Participation), confirming your participation on both days by Monday, November 23. Otherwise, your spot will be given to applicants on the waiting list.”

**No evidence in conversation that confirmation was sent.** As of Nov 28, follow up promptly if needed; do not send a confirmation without explicit user authorization.

User asked for an email clarifying the *nature of the hackathon*. Final discussed draft:

> Subject: A51 AI x Bio Hackathon – Question About the Format  
> Hello,  
> Could you clarify the nature of the hackathon? Is it primarily an ML competition focused on prediction accuracy, or is there also room for developing innovative tools and exploring broader approaches?  
> Best regards

An earlier draft also asked whether evaluation focuses on ML prediction performance versus novel tools/applications. Neither draft is known to have been sent. A separate earlier draft asked about AWS GPU resources/quotas.

## 3. Participant and intended team

### Participant

- Background: **AI, software engineering, data science**; can implement modeling pipelines, pretrained-encoder inference, ML training, evaluation, APIs, visualization, and cloud infrastructure.
- Goal: **enter the BioAI domain**, gain **fast hands-on exposure to biological data, tools, and models**, apply existing AI engineering skill to meaningful scientific problems, and collaborate with researchers.
- Final brief application statement prepared together:

> “I'm eager to enter the BioAI field, gain hands-on experience with biological tools and models, and apply my AI skills to real challenges.”

- Interests expressed: existing binding-prediction model fine-tuning (as opposed to fine-tuning only ESM/RNA-FM encoders), structural/docking-derived input features, an interactive mutation explorer, possible sequence evolution/optimization, practical BioAI software.
- Local GPU machine is **not known to be available**. Considering organizer-provided AWS credits, Google Colab, cloud GPU rental, or hosted structure-prediction API (NeuroSnap).

### Prospective teammate — experimental protein engineer

Participant shared a Google Scholar publication list associated with **K. E. Mironova**. Publication themes:

- Genetically encoded `4D5scFv-miniSOG` immunophotosensitizer selectively targeting HER2-positive cancer cells (Theranostics, 2013).
- `DARPin-mCherry` hybrid protein for targeting/visualization of HER2-positive tumor cells (Biochemistry Moscow, 2014).
- MiniSOG/phototoxicity and targeted photokilling, photoactivation of riboflavin using upconversion nanoparticles, and molecular visualization.
- Familiar with engineered binders, recombinant fusion proteins, molecular recognition, experimental validation, and assay-specific limitations.

**Do not infer RNA-binding expertise from these papers.** The provided list is primarily protein engineering/biophotonics rather than RNA biology. Also, much of the list dates from 2013–2018; present-day specialization was not established. The teammate's actual availability/participation is not confirmed.

Potential teammate roles (substantive, not only pitching): interpret assay protocol and biological labels; detect batch effects and misleading negatives; suggest relevant protein-side properties (charged patches, domains, disorder, residue composition); understand binding specificity and biological plausibility; assess model errors; help design defensible validation and biological hypotheses. If RNA-specific experimental/structural expertise becomes crucial, consider a third RNA specialist.

## 4. What the ML task may actually be

Event advertises predicting **RNA–protein binding** with an experimental dataset, but **no exact target is confirmed**. Possible targets:

1. **Binary interaction classification:** pair of RNA and protein sequences → binder / nonbinder or binding score.
2. **Quantitative binding affinity:** pair → measured affinity (e.g. Kd, ΔG or assay-specific response); do not equate differently measured labels.
3. **Binding-site/interface prediction:** RNA nucleotides and/or protein residues involved in binding.
4. **Mutation-effect prediction:** changes in binding as RNA or protein variants differ.

Hypothetical schema (not known to be real):

```csv
protein_seq,rna_seq,label
MARGKKIG...,AUGCUAGC...,1
MKLVTF...,GCAUUAGC...,0
```

**First-day investigation** must establish:

- What precisely do assay labels represent? How were negatives obtained? Do zeros indicate tested non-binding, missing measurement, or below detection threshold?
- Number of unique proteins, unique RNAs, and paired measurements; lengths; sequence similarity/redundancy; replicates; batch/source effects; missingness.
- Whether dataset is predominantly **one/few proteins with many RNA variants** or **many proteins and many RNAs**. This changes which encoder/interaction model should be adapted.
- Is the leaderboard random-pair held-out, RNA-held-out, protein-held-out, or protein-family-held-out? Are public score and scientific novelty both assessed?
- What are the permitted external datasets/models? Are external pretrained checkpoints allowed? Is inference via commercial API allowed?

### Validation / leakage

Key concern raised repeatedly: random splitting can be overoptimistic when closely related protein families, RNA sequences, replicated constructs, or assay batches occur in both train and validation. Test random-pair metrics *only if it matches evaluation*, but also investigate protein-held-out / protein-family-held-out and RNA-family-held-out splits when sufficient data exist. Confirm similarity clusters and calibration. Avoid false claims that structural confidence equals binding probability.

Metrics by task:

- Classification: **AUPRC**, AUROC, calibration, possibly log loss / MCC depending on imbalance and official metric.
- Regression/affinity: MAE, RMSE, Spearman/Pearson; label transformations consistent with underlying assay.
- Mutational ranking: within-protein or within-parent rank correlation, pairwise ranking accuracy when measured mutation pairs exist.

## 5. Scientific / methodological ideas discussed

### Historical background / rationale

- Earlier handcrafted/biophysics and classical ML: **catRAPID**, **RPISeq**, **GraphProt** (k-mers, physicochemical properties, RNA secondary structure; SVM/RF).
- CNN/sequence-pattern era: **DeepBind**, **iDeep/iDeepS**; networks learned RNA motifs automatically.
- Structure/context/multitask era: **DeepRiPe**, **RNAProt**, **PrismNet**, graph-based RNA methods.
- Biological foundation models: **ESM-2 / ESMC** (protein), **RNA-FM / ERNIE-RNA** (RNA); leverage unlabeled sequence pretraining.
- Joint/cross-modal interaction architectures: **ProRB** and others, with protein/RNA fusion and interaction-aware objectives.
- Structure-aware methods may add geometry, but do not automatically provide binding affinities.

Avoid declaring a universal progression of accuracy: methods have different targets, datasets and evaluation splits. Better data, negatives and held-out generalization can matter more than architectural sophistication.

### Model shortlist

| Model/tool | Approximate role | Notes / caveats |
|---|---|---|
| **ProRB** | Protein–RNA paired model: joint pretraining, affinity, binding-site mapping, RNA generation | Top candidate for **fine-tuning an existing binding model**; inspect checkpoint and code details; see §7. |
| **PaRPI** | RBP/RNA binding-site/experimental-context predictions | Relevant only if hackathon task matches CLIP/RBP setup; not automatically a generic binary pair predictor. |
| **M2-PRNet** | Structure-informed protein–RNA binding affinity | Investigate if target is quantitative affinity and input structures/features feasible. |
| **CoPRA** | Protein–RNA affinity / structure-informed modeling | Public resources: https://github.com/hanrthu/CoPRA |
| **RPI-PLMGNN** | Sequence-based interaction classification | Availability of usable checkpoints not independently established in current handoff. |
| **RPISeq** | Classical interaction-prediction baseline | Simpler than modern end-to-end neural transfer learning. |
| **PRA-Pred** | Structural affinity-related scoring | Depends on appropriate 3D inputs. |
| **ESM-2 / ESMC + RNA-FM** | Paired pretrained embeddings | Useful independent baseline even when existing binding models are unavailable. |
| **ViennaRNA/RNAfold** | RNA secondary structure / accessibility | Cheaper and more testable first addition than 3D complex inference. |
| **RoseTTAFold2NA** | 3D protein–nucleic acid structure prediction | Legacy, heavier pipeline/MSA databases; not binding classifier. |
| **RoseTTAFold3 (RF3)** | All-atom complex structure prediction | Useful candidate structure feature generator; not validated binary binder classifier or Kd estimator. |
| **Boltz-1/Boltz-2** | Biomolecular complex structure prediction | Alternate structural predictor, often computationally heavy. |
| **HDOCK** | Protein–RNA docking | Generate candidate poses; docking scores not trustworthy direct affinity labels. |
| **OpenMM** | Atomistic molecular dynamics | Too risky for main 48-hour binding ML effort; optional tiny demonstrator. |

### Key strategy distinction

The user specifically corrected an earlier misunderstanding: **they want to fine-tune an already trained RNA–protein *binding prediction model*, not merely fine-tune a general ESM protein encoder.** The intended process is transfer learning from model weights that already encode interaction-specific knowledge.

Candidate comparison on *identical splits*:

- Existing binding predictor **zero-shot**.
- Existing predictor with **new/retrained output head**, frozen pretrained backbone.
- **Partial fine-tuning of binding interaction layers** plus head.
- Independent frozen ESM/RNA-FM baseline + CatBoost/MLP.
- Optionally same architecture trained from scratch (if time permits) to quantify benefit of interaction-specific pretraining.

Check whether initial pretraining includes *only positive interacting pairs*; if so, a new binary classification head must learn meaningful negatives, not assume affinity regression maps naturally to P(binding).

### Structural features (secondary workstream)

Possible RF3/HDOCK-derived features **after** obtaining predicted complexes:

- Inter-chain residue/atom contact counts and contact-distance statistics.
- Candidate interface size and buried solvent-accessible surface area.
- Steric clash count and geometrical H-bond candidates.
- RNA accessibility, interface residue/nucleotide composition.
- Confidence metrics and (if output offers these in the selected model) interface PAE/distogram uncertainty.
- Electrostatic descriptors only after suitable charge/physics calculations; not merely a byproduct of Cartesian coordinates.

**Warning:** RF3 can return a plausible-looking complex even for nonbinding pairs; feature gain must be tested against sequence-only baseline under matched validation. Never interpret structural predictor confidence as direct interaction probability or affinity. If structures are unavailable for most examples, consider a separate structure-based *reranker* for a small subset instead of pretending to have full train/test structural features.

## 6. Product/demo ideas discussed

**RNAForge** (proposed working name; not an agreed official project name) — “Design, Explore, Validate RNA–Protein Interactions.”

Possible components, ranked roughly by two-day practicality:

1. **Mutation Explorer / mutational landscape:** for a selected protein–RNA pair, scan single-nucleotide or amino-acid substitutions; show heatmap of change in predicted binding score. Must clearly label as **model-derived hypotheses**, not measured mutation effects.
2. **Active Learning / experiment selection:** rank a small panel of candidates balancing high predicted binding, uncertainty, diversity and negative controls; more useful to wet-lab collaborator than just outputting top 100 model scores.
3. **3D Binding Explorer:** show predicted complex, contacts and interface; use RF3/HDOCK only if time/resources permit.
4. **Evolution Explorer:** iterative mutation search optimizing model score, with uncertainty, diversity and structural constraints. Avoid calling this experimentally validated directed evolution or treating model-score increases as genuine improvement; risk of exploiting predictor errors.

**Priority:** win trust with a well-evaluated ML predictor first. If competition rewards prediction accuracy only, 3D visualization/product may not help score and should be optional. If judges reward novel tools/biological impact, Mutation Explorer + experiment recommendation can strengthen story.

Potential final project claim:

> “Can biological RNA structure and/or model-predicted RNA–protein interface features improve binding prediction over pretrained sequence embeddings on a correctly held-out experimental dataset?”

Alternative if mutation measurements exist:

> “Can mutation-aware training improve ranking of RNA (or protein) substitutions that alter binding, with a practical interface for experimental prioritization?”

These are **hypotheses to test**, not verified results.

## 7. ProRB v2.2: detailed evidence from uploaded README

**Repository:** https://github.com/ymaa19/ProRB/tree/v2.2  
**Zenodo release cited by participant:** https://doi.org/10.5281/zenodo.21447682  
**ProRB paper:** https://academic.oup.com/nar/article/54/17/gkag870/8787012  
**Primary inspected file:** participant-uploaded `README.txt` (the only repository file actually provided in chat).

**README project description:** “ProRB: A Structure-free Unified Framework for Joint Prediction and Design of Protein-RNA Interactions.” It claims joint protein–RNA masked language model pretraining, affinity estimation, interface site mapping, and de novo RNA sequence generation.

### Repository tree named in README

```text
ProRB/
├── model/
│   ├── model.py                  # ProRB and RNA-FM model definitions
│   └── attn.py                   # ProRComAttnModule cross-modal attention
├── utils/
│   ├── dataset.py               # ProteinRNADataset
│   └── tokenizer.py
├── fm_model/
│   ├── rnafm/                   # local RNA-FM pretrained config/weights location
│   └── esm3/                    # local ESMC pretrained config/weights location
├── requirements.txt
├── README.txt
├── 1_pretrain/
│   ├── pretrain.py              # complete joint MLM pretraining code
│   └── pretrain.sh
├── 2_binding_affinity/
│   ├── predict_affinity.py      # affinity model / inference wrapper
│   └── predict_affinity.sh
├── 3_binding_site/
│   └── predict_bind_site.sh     # interface site evaluation
└── 4_rna_generation/
    ├── finetune_decoder.py      # downstream RNA generation decoder fine-tune
    ├── finetune_decoder.sh
    └── generate.py
```

### Supported claims based on the file

- The README explicitly says **complete joint MLM foundation pretraining code** is provided; input training CSV has `prot_seq`, `rna_seq` columns.
- The README explicitly documents an **affinity prediction inference/evaluation** workflow, not an affinity **fine-tuning** workflow.
- It explicitly documents **RNA sequence generator decoder fine-tuning**, which is a different task.
- Foundation weights locations are configured in local `fm_model/rnafm` and `fm_model/esm3` directories; scripts refer to paths such as `--pretrained_weights_path`.
- Python **3.10**, Conda, PyTorch CUDA **12.1** installation example (`pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121`), `pip install -r requirements.txt`.
- Local cluster filesystem paths in shell/Python files must be adjusted before use.
- The README does **not** confirm a ready-to-download **jointly pretrained ProRB interaction checkpoint**, nor a clean script for fine-tuning the **binding affinity predictor** on a new dataset. Its mention of pretrained weights is not proof they ship in the archive.
- The README does **not** specify GPU VRAM minima.

### Agent verification checklist (highest priority)

1. Fetch/inspect actual `model/model.py`, `model/attn.py`, `2_binding_affinity/predict_affinity.py`, associated `.sh`, `requirements.txt`, and any checkpoint files from the **v2.2** release.
2. Determine whether weights are for (a) RNA-FM/ESMC only, (b) joint ProRB MLM pretraining, and/or (c) affinity-fine-tuned head. Identify exact downloadable URLs and license.
3. Trace data shape, tokenization, sequence length caps, paired batches, masking, normalization, target conventions, output units, and checkpoint-loading.
4. Identify minimal code modification for affinity/classification head fine-tuning on a custom CSV. Do **not** confuse RNA decoder fine-tune with affinity model fine-tune.
5. Run one smoke-test inference and 10-batch training test **before** any sizable compute commitment.
6. Profile real VRAM and seconds/sample for representative lengths.

### Related benchmark/data links from participant

- PRI30K and PRA201 cited as sourced from https://huggingface.co/datasets/Jesse7/CoPRA_data/tree/main
- Binding-site datasets cited from https://yanglab.qd.sdu.edu.cn/Q-BioLiP/
- FoldBench: https://github.com/BEAM-Labs/FoldBench
- Whether PRI30K has negatives and whether PRA201 is appropriate for the hackathon task must be verified; do not assume.

## 8. Hardware, AWS credits, and possible compute strategy

User does not know whether they will have a suitable local GPU. Organizer publicity mentions **compute/AI credits**, and participant believes **AWS credits** may be provided; **credit amount, instance access, GPU quotas, account structure, and allowable services are unconfirmed**.

Potential paths:

- **AWS EC2:** `g6` (NVIDIA L4 24 GB), `g6e` (NVIDIA L40S 48 GB), bigger P-series GPU if provisioned. These are *examples*, not a guarantee that particular instance types/regions/accounts/quotas are available. Current pricing must be checked at provisioning.
- **Google Colab:** useful for notebook prototyping/frozen embeddings, but GPU type, uptime and uninterrupted availability aren't guaranteed.
- **NeuroSnap RF3 service:** https://neurosnap.ai/service/RoseTTAFold3 — possible external hosted protein–RNA structure-prediction API; check pricing, rate limits, ToS, allowed data and programmatic batch access. Not guaranteed covered by AWS credits.
- **Ad hoc cloud GPU rental:** useful for specialized short workloads, but environment provisioning can consume substantial time.
- **Local/CPU:** CatBoost, feature extraction, evaluation, small Streamlit/Gradio interface can run without GPU once embeddings/structures are cached.

### AWS billing / operational mechanics discussed

- For common Linux EC2 On-Demand configurations, compute is billed while **running**, including installation, package downloads, debugging, and GPU idle time. Typically per-second with a 60-second minimum (verify instance/OS-specific terms).
- **Stopping** an EBS-backed instance stops its compute billing; attached persistent **EBS volumes** remain billable, and installed files generally persist. **Terminating** may delete the root disk depending on configuration.
- Restarted instances may not obtain the same GPU capacity; additional cloud resource charges can persist.
- Savings: prepare a Docker/container image and predownload models on cheap compute or locally, upload images/weights to persistent storage, activate GPU only for training/inference, stop it when idle.
- Use cost budgets/alerts and track spending; budgets generally are **not immediate hard caps**.
- Crucial: AWS credit balance ≠ actual ability to launch GPUs. **EC2 GPU vCPU service quotas can be zero** for newly provisioned accounts; organizers must enable appropriate quotas and capacity.

**Suggested working infrastructure:** 24 GB GPU for manageable ESM-2/embedding/partial fine-tune workloads; 48 GB+ for larger structural inference. These are engineering guesses, not authoritative minima for ProRB v2.2. Sequence lengths and batch sizes dominate VRAM; profile first.

### Organizer compute question previously drafted (not known sent)

> Could you clarify what AWS resources will be available during the hackathon? Specifically, will participants have access to GPU instances (G6/G6e/P-series), with the necessary quotas already enabled, or only general AWS credits? I'd like to prepare for running biological foundation models and RNA–protein structure prediction.

## 9. Practical two-day execution plan

**Principle:** complete a valid entry before the ambitious research extension. Allocate ~70% to ML/evaluation, ~20% biology-informed experiments, ~10% demo, adjusting if judges prefer tools over leaderboard performance.

| Elapsed project window | Work | Owner / output |
|---|---|---|
| Hours 0–4 | Inspect dataset, label meaning, assay, splits, duplicates, official metric, available AWS GPU | Both; reproducible benchmark setup |
| Hours 4–10 | k-mer/physicochemical feature baseline; CatBoost/logistic reg.; first validation score | AI engineer + biology review |
| Hours 10–20 | Existing ProRB checkpoint smoke test and adaptation **if available**; otherwise ESM/RNA-FM frozen embeddings + MLP/CatBoost | AI engineer; second benchmark |
| Hours 20–28 | Cheap biology features (RNA structure/accessibility, protein composition), ablations, error analysis | Both; measured comparison |
| Hours 28–38 | **Exactly one** stretch: fine-tune ProRB interaction layers, mutation ranking, or RF3 structural reranking | Both; one clear experimental claim |
| Hours 38–48 | Freeze pipeline, run held-out evaluation, create focused Mutation Explorer demo if appropriate, presentation and reproducibility | Both |

The time windows are planning placeholders rather than a requirement to work continuously for 48 hours. If data or compute arrive late, adapt aggressively. If no suitable ProRB checkpoint exists, skip interaction-specific fine-tuning instead of trying to recreate pretraining during the event.

### Useful experiment ladder

- **M0** — handcrafted sequence + biology features → classical model.
- **M1** — frozen ESM/RNA-FM embeddings → CatBoost/MLP.
- **M2** — pre-trained binding predictor, zero-shot → metric on exact target.
- **M3** — pretrained predictor, head-only adaptation.
- **M4** — pretrained predictor, partial interaction-layer fine-tuning.
- **M5 (optional)** — RNAfold secondary structure and accessibility.
- **M6 (optional)** — RF3 structure features on matched subset; assess performance against same subset's sequence-only baseline.

Not all steps must run. Prioritize reproducible comparisons and use the official target metric. Use validation for tuning; avoid using final hidden leaderboard as an uncontrolled optimizer.

### Stretch demo: mutation explorer

For a chosen RNA+protein pair, scan single-base substitutions (or protein substitutions if appropriate), compute changes in **predicted score**, show mutation heatmap, uncertainty, and candidate experimental panel. If model was not validated on mutation-effect measurements, show prominent caution: these are **hypotheses**. A learned high score does not establish real in-vitro or in-cell binding, and optimization trajectories can exploit model errors.

## 10. Decisions made, suggestions, and unresolved facts

### Discussed preferences / decisions

- User is primarily interested in real BioAI learning and hands-on adoption of models/tools, not simply creating a flashy app.
- User increasingly suspects hackathon may be **primarily an ML leaderboard challenge**; this is a **hypothesis**, not confirmation.
- User's intended use of RF3/docking is **as features for ML**, not as the primary physical binding evaluator.
- User explicitly wants to explore **fine-tuning pre-existing binding prediction models**, especially ProRB, rather than only fine-tuning generic sequence encoders.
- User likes the notion of a useful downstream tool (Mutation Explorer, possible evolution/search), but agrees its priority depends on judging criteria.

### Unknowns needing direct verification

1. Has the user confirmed attendance for **both days**? Was the Nov 23 deadline met or an exception granted?
2. Is teammate registered and attending? Team composition/limit?
3. Is hackathon a strict model-score competition, broader scientific research competition, product/tool demo, or mixture?
4. Exact dataset schema, assay, volume, number of distinct proteins/RNAs, protein/RNA lengths, experimental negatives, units, splits and official metrics?
5. External-model/data restrictions, commercial API allowance, dataset confidentiality and IP?
6. AWS credit amount, account access, GPU instance service quotas, regions, image availability, and limits?
7. ProRB v2.2: genuinely pretrained *interaction-specific* weights, affinity weights, training code path, licensing, GPU profile?
8. Are third-party hosted RF3 APIs permitted? Does any RF3 result actually add predictive value?

## 11. Immediate agent tasks, in priority order

**Research/ML agent**

1. Inspect the **actual ProRB v2.2 code + checkpoints**, not just README; report what can be fine-tuned, licensing, input/output schemas, GPU usage, and reproducible commands.
2. Prepare a clean sequence-pair data interface that can switch among classification, affinity regression, and mutation pairs.
3. Implement leakage-aware benchmarking + sample/sequence deduplication + baseline CatBoost.
4. Prepare frozen embeddings + caching for unique protein and RNA sequences; isolate optional ProRB transfer module.
5. Prepare ViennaRNA feature extractor; hold structural model work as optional.

**Infrastructure agent**

1. Build repeatable Docker/Conda environment with model cache and explicit GPU smoke test.
2. Define AWS EC2 provisioning, persistence (EBS/S3), instance shutdown, approximate budget, quotas, and fallback Colab plan.
3. Benchmark actual runtime & VRAM on short/medium/long sequence cases.

**Biology agent / teammate**

1. Review assay protocol and negative-label meaning with organizers/mentors.
2. Identify likely confounders, proper controls, RNA-folding relevance, and protein family overlaps.
3. Propose one testable biology-feature ablation and select a scientifically meaningful demo pair.

**Presentation/product agent**

1. Confirm rubric and whether tooling is rewarded.
2. Prepare minimal Mutation Explorer UI only after model input/output settles.
3. Frame claims rigorously: improvement over comparable baseline, proper split, uncertainty, and what remains unvalidated experimentally.

## 12. Links and source inventory

**Primary participant-provided / uploaded**

- Event: https://luma.com/pc12oeyn
- Organizer: mailto:contact@a51tx.com
- ProRB v2.2: https://github.com/ymaa19/ProRB/tree/v2.2
- ProRB Zenodo DOI: https://doi.org/10.5281/zenodo.21447682
- ProRB paper: https://academic.oup.com/nar/article/54/17/gkag870/8787012
- PRI30K and PRA201 reference: https://huggingface.co/datasets/Jesse7/CoPRA_data/tree/main
- Q-BioLiP binding-site source: https://yanglab.qd.sdu.edu.cn/Q-BioLiP/
- FoldBench: https://github.com/BEAM-Labs/FoldBench
- Teammate Scholar profile: https://scholar.google.com/citations?user=UtFJ-KAAAAAJ&hl=ru
- Uploaded `README.txt` for ProRB v2.2: source of actual described file tree and workflow; copied verbatim only in part in §7.

**Other tools/models discussed; these are leads, not all inspected in this handoff**

- NeuroSnap RoseTTAFold3: https://neurosnap.ai/service/RoseTTAFold3
- RoseTTAFold2NA: https://github.com/uw-ipd/RoseTTAFold2NA
- Foundry / RF3: https://github.com/RosettaCommons/foundry
- Boltz: https://github.com/jwohlwend/boltz
- PaRPI: https://github.com/ljquanlab/PaRPI
- M2-PRNet: https://github.com/CSUBioGroup/M2-PRNet
- CoPRA: https://github.com/hanrthu/CoPRA
- HDOCK: http://hdock.phys.hust.edu.cn/
- OpenMM: https://openmm.org/
- Colab: https://colab.research.google.com/

---

## Final guidance for downstream agents

**Do not overengineer before seeing the dataset.** The main contest goal is unknown. The most valuable early action is to establish a working benchmark and determine whether **actual ProRB interaction-pretrained weights** are obtainable. A useful two-day outcome is one reproducible, biologically credible improvement over a defensible baseline, with an optional lightweight exploration interface. Avoid making claims of experimental binding validation, broad generalization, or actual mutation effects from AI-generated 3D structures or scores alone.