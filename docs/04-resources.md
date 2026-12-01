> **⚠️ SUPERSEDED 2026-12-01.** Written before the problem statement was released, from the
> teaser page. The label is `rscore` and is **positive** with binding, not `brightness` inverse to
> it. The authority is `sources/data_set/README.md`. Read this doc for strategy, not for facts.

# 04 — Resource landscape: verified, with download verdicts

All "verified" rows were checked on **2026-11-28** by fetching the actual release page and reading the
file listing. Sizes and filenames are as published. Anything not marked verified is a lead.

## 0. Headline findings

1. **ProRB ships no weights.** The Zenodo v2.2 release (`10.5281/zenodo.21447682`) is a single
   **55.9 kB zip of code**. The GitHub tag has no checkpoint links; its README tells you to supply
   *your own* paths for RNA-FM and ESMC weights and, for decoder fine-tuning, "your pre-trained ProRB
   model weights". **There is no pretrained ProRB interaction checkpoint in the public release.**
   → The plan in `01-brief.md` to "fine-tune an existing RNA–protein *binding* model, not just an
   encoder" **has no artifact to stand on**. Reproducing ProRB's joint pretraining during a 20-hour
   hackathon is not feasible. Drop it from the critical path; keep it as a 30-minute "did weights
   appear?" check and, if not, mine the repo for its **architecture idea** (cross-modal attention
   between RNA-FM and ESMC token embeddings) which you can re-implement in ~80 lines on top of frozen
   embeddings. That re-implementation is a legitimate, honest contribution.
2. **The usable pretrained stack is: RNA language models + ViennaRNA + (optionally) co-folding.**
   Those are all genuinely downloadable today.
3. **Co-folding models are weakest exactly on RNA-containing complexes** — Anthropic's own data shows
   their scores collapsing on the one sgRNA-containing target. Budget accordingly.

## 1. Datasets — verified

| Resource | What it is | Size / files | License | Verdict |
|---|---|---|---|---|
| **RPI-Zero benchmark** <br> `zenodo.org/records/23748141` | RNA–protein interactions from CLIP peaks with **unseen-RNA / unseen-protein / unseen-pair splits** already built. ~2.07M examples, ~971k positive. Negatives are length-matched and popularity-matched decoy transcript regions — i.e. the shortcut-resistant kind. | 886.8 MB: `rpi_zero_benchmark.tar.gz` 96.3 MB (parquet per slice), `rpi_zero_splits.tar.gz` 350.1 MB, `clip_peaks_raw.tar.gz` 440.4 MB, README, checksums | CC-BY-4.0 | **READY. Download this one first.** Best single artifact in the field right now: it hands you the leakage-controlled splits you'd otherwise spend hours building. Code at `github.com/ciceklab/RPI-Zero`. Needs hg38 + GENCODE separately if you rebuild from raw. |
| **CoPRA data** <br> `hf.co/datasets/Jesse7/CoPRA_data` | PRI30k (interactions) + PRA310 (affinity) + mCSM_RNA (mutation effects) | `PRI30k.zip` 2.56 GB, `PRA310.zip` 91.3 MB, `mCSM_RNA.zip` 18.6 MB | MIT | **READY.** Note: the brief said "PRA201" — the repo actually has **PRA310**. `mCSM_RNA` is the interesting one for us: **RNA mutation → ΔΔ binding**, the closest public analogue to a mutational landscape task. |
| **FoldBench** <br> `github.com/BEAM-Labs/FoldBench` | Structure-prediction benchmark incl. **70 protein–RNA interfaces** + evaluation code | repo small; ground-truth CIFs via a separate Google Drive link | MIT | **READY** for targets + eval code. Use it to sanity-check any co-folding tool on protein–RNA *before* trusting it. |
| **Q-BioLiP** <br> `yanglab.qd.sdu.edu.cn/Q-BioLiP/` | Curated biological complexes, binding-site level | not verified | check | Lead. For binding-site tasks only. |
| **RNAInter / RPI488 / RPI369 / RPI2241 / RPI1807** | Classic interaction sets used by older papers | small | varies | Legacy baselines. Negatives are random re-pairings → **known false-negative problem**. Use only for comparison to published numbers, never as your validation. |

## 2. Models — verified

| Resource | What | Size | License | Verdict |
|---|---|---|---|---|
| **MultiMolecule** <br> `hf.co/multimolecule` | RNA language models, HF-native, one consistent API. Confirmed present: `rnafm` (99.5M), `mrnafm` (0.2B), `rnafm-ss` (0.1B), `rnaernie` (86.7M), `rnabert` (515k), `unirna`, `calm` (85.7M), plus RNA-structure models `ufold` (8.65M) and `bpfold` (48.4M). 121 models total across 5 listing pages. | small — all fit on any GPU | **AGPL-3.0-or-later** at the framework level | **READY and your primary dependency.** This is the single most convenient way to get RNA embeddings. ⚠️ **AGPL** — fine for a hackathon, flag it if anyone talks about commercialising. Per-model licenses not individually checked. RiNALMo and UTR-LM were not confirmed on page 1; check pages 2–5 if you want them. |
| **ESMFold2 / ESMFold2-Fast** <br> `hf.co/biohub/ESMFold2` | Protein structure prediction, 7B params, safetensors, `pip install esm`. ESMFold2-Fast is single-sequence (no MSA). | ~28 GB in F32 | **MIT**, ungated | **READY.** Anthropic's campaign used these as its *primary* ranking filters and found ESMFold2-Fast (macro-AP 0.62) beat AlphaFold3 (0.55). Protein-only though — check nucleic-acid support before counting on it here. |
| **Boltz-2** <br> `github.com/jwohlwend/boltz` | All-atom co-folding + binding affinity. Accepts protein/DNA/RNA/ligand. | ~GBs | MIT (permissive, commercial OK) | **READY**, and the most practical protein–RNA co-folder: it takes MSAs for protein chains only, so it **folds RNA from sequence alone** — no RNA MSA pipeline needed. The realistic choice if you want structure. |
| **Protenix v2** | Co-folding, AlphaFold3-architecture | GBs | open | Lead. Anthropic's third ranking model. |
| **OpenFold3 weights + AF3 inference code** <br> `github.com/sokrypton/alphafold3` | AF3 architecture with openly-released weights | GBs | check | Lead. Route around AF3's restricted weights. |
| **RoseTTAFold3** | All-atom complex prediction | GBs | check | Lead. Checkpoint seen referenced as `rf3_foundry_09_21_preprint`. Note the **2021-09 training cutoff**. Heavier setup. |
| **ViennaRNA** | RNA secondary structure, MFE, base-pair probabilities, accessibility | tiny, CPU | free | **READY, install today.** `conda install -c bioconda viennarna`. Highest value-per-minute item on this entire page. |
| **ProRB** | Cross-modal protein–RNA attention, affinity + RNA generation | 55.9 kB code | CC-BY-4.0 | **CODE ONLY, NO WEIGHTS.** See §0.1. |
| **PaRPI**, **M2-PRNet**, **CoPRA**, **RPI-PLMGNN** | Various protein–RNA predictors | — | — | Leads; checkpoints unverified. Deprioritised — see `03-strategy.md` §1 on why cross-protein models may be irrelevant here. |

## 3. What to download **before** you arrive

Venue wifi with 40 people pulling multi-GB checkpoints is a predictable disaster. Do all of this at
home. Target: everything cached under `data/`.

**Tier 1 — must have (a few GB, ~30 min)**
```
conda/mamba env + pytorch(cu121) + multimolecule + viennarna + catboost + scikit-learn
hf.co/multimolecule/rnafm            # RNA-FM weights
hf.co/multimolecule/rnaernie         # second RNA LM for ensembling
zenodo 23748141  rpi_zero_benchmark.tar.gz   (96 MB)
```
**Tier 2 — strongly recommended (~3 GB)**
```
hf.co/datasets/Jesse7/CoPRA_data  →  mCSM_RNA.zip (19 MB), PRA310.zip (91 MB)
hf.co/multimolecule/mrnafm, rnafm-ss, bpfold
FoldBench repo + its protein-RNA targets CSV
```
**Tier 3 — only if you intend to do structure (~30+ GB, do it overnight)**
```
boltz weights  (pip install boltz; then run once to trigger weight download)
biohub/ESMFold2-Fast
```
**Skip entirely unless the task turns out to need it:** PRI30k.zip (2.56 GB), raw CLIP peaks
(440 MB), hg38, RoseTTAFold2NA + its MSA databases (hundreds of GB — a trap).

Run `scripts/predownload.sh` and `scripts/smoke_test.py`.

## 4. What to actually *try* before Dec 1

Don't just download — run each one once, so day 1 has zero setup risk. In rough order of value:

1. **ViennaRNA on an 80-mer**: fold it, get MFE and per-base unpaired probabilities, turn that into a
   feature vector. 20 minutes. This will very likely be in your winning feature set.
2. **RNA-FM embedding round-trip**: embed 1,000 random 80-mers, cache to `.npy`, time it, note VRAM.
   You need to know "seconds per 1k sequences" before you plan day 1.
3. **End-to-end dry run on a fake dataset**: generate a synthetic 80-nt library with a planted motif
   + a planted epistatic pair, then run M0→M1→M3 and confirm your pipeline recovers the motif. This is
   the single highest-value prep task — it tests your *code*, not your luck, and it gives you a
   known-answer rig for debugging on the day. `scripts/make_synthetic_library.py`.
4. **Leakage-split utility**: implement held-out-by-Hamming-distance and held-out-by-cluster splits and
   verify on the synthetic data that random-split scores are inflated. You will show this plot to
   judges.
5. **Boltz-2 on one protein+RNA pair**: just confirm it installs and produces an mmCIF. Time it.
   If it takes >10 min/complex, structure is out of scope for the hackathon and you've saved yourself
   a disaster.
6. **Claude API round-trip** with a tool-calling loop (see `05-llm-playbook.md`).

## 5. Sources

- [RPI-Zero benchmark (Zenodo)](https://zenodo.org/records/23748141)
- [CoPRA_data (Hugging Face)](https://huggingface.co/datasets/Jesse7/CoPRA_data/tree/main)
- [FoldBench](https://github.com/BEAM-Labs/FoldBench)
- [MultiMolecule RNA models](https://huggingface.co/multimolecule/models)
- [ESMFold2 weights](https://huggingface.co/biohub/ESMFold2)
- [ProRB v2.2 Zenodo release](https://zenodo.org/records/21447682) · [ProRB GitHub](https://github.com/ymaa19/ProRB/tree/v2.2) · [ProRB paper, NAR 2026](https://academic.oup.com/nar/article/54/17/gkag870/8787012)
- [Boltz-2 preprint](https://www.biorxiv.org/content/10.1101/2025.06.14.659707v1.full)
- [Generalizable mRNA–protein interaction prediction depends on protein diversity (J. Cheminformatics 2026)](https://link.springer.com/article/10.1186/s13321-026-01197-3)
- [Limits of deep-learning-based RNA prediction methods (NAR 2026)](https://academic.oup.com/nar/article/54/16/gkag813/8769247)
- [Systematic benchmark of ML for protein–RNA interaction prediction](https://www.biorxiv.org/content/10.1101/2023.02.14.528560.full.pdf)