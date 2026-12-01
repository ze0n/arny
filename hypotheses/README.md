# Hypotheses

Each hypothesis is a **patch on the config dict**, never a code branch and never a copy of the
model file. That is the whole design: `H24 + H26 + H36` is a dict update, so combinations,
replays and ablations are free. Branches would need C(n,k) merges to test k of n together.

**Reproducibility is already handled by two columns in `runs/log.csv`:** `config_hash` says what
was switched on, `git_commit` says which code it ran against. To replay exactly:
`git checkout <sha>` then `--hyp <id>`. Nothing needs to be snapshotted into these folders.

> **The one rule that matters: commit before any run whose number you might show someone.**
> `dirty=1` means the SHA does not identify the code that ran. All 53 synthetic runs were dirty.

## 2026-12-01: the registry after the reveal

The problem statement, judging criteria and dataset landed on 30 November. The task is **not** the
one the prep docs were written for, and the registry has been rebuilt around what arrived.

| prep assumed | the dataset is |
|---|---|
| many proteins on both sides, a sparse interaction matrix | **3 coat proteins** (PP7, MS2, Qβ) × 9,850 sites, 6,003 fully crossed |
| ~80 nt SELEX aptamers with near-duplicate families | **14–27 nt designed hairpins**, 48 explicit design families |
| bounded brightness, saturating at both ends | **`rscore`**, an unbounded log-likelihood ratio, −249 to +42.7, median −0.86 |
| structure to be computed with ViennaRNA | **`structure` and `mfe` ship in the file**; `mfe` alone reaches ρ = −0.31 |
| leaderboard-adjacent accuracy | **no leaderboard**; originality, generalisation, rigour, insight |

**The organisers' actual question** is *"Can we enhance function prediction given an assay, drawing on
information from outside?"* — Katz et al. reached ρ ≈ 0.5 on this data with nothing external; replicates
bound the ceiling near **0.87**. Everything here answers *where does the outside information come from,
and does it survive an honest split.*

Every element of the problem statement, and where it is handled:

| the problem statement asks for | hypothesis |
|---|---|
| Graphs — nucleotides as nodes, pairs as edges | [H33](H33-graph-representation/hypothesis.md) |
| Graphs — "each assay can hang off the same structure as its own kind of edge" | [H37](H37-graph-assay-bridge/hypothesis.md) |
| Pretrained models, "look under the hood" | [H35](H35-rna-lm-choice/hypothesis.md), [H10](H10-rna-fm-embeddings/hypothesis.md) |
| Pretrained models — the protein-conditioned generators (RNAFlow, RNA-BAnG, gRNAde) | [H38](H38-conditioned-generators/hypothesis.md) |
| Biophysics — stem, bulge, loop, pair identity by distance from the loop | [H24](H24-hairpin-anatomy/hypothesis.md) |
| Biophysics — ensemble diversity, folding energy | [H05](H05-rna-structure/hypothesis.md) |
| Biophysics — "thermodynamics can enter as a term in the model itself" | [H39](H39-folding-as-a-term/hypothesis.md) |
| Design, not only prediction — and "say what would falsify it" | [H34](H34-orthogonal-design-round/hypothesis.md) |
| Side quest: train MS2+PP7, predict Qβ; homology makes it easier | [H29](H29-leave-one-protein-out/hypothesis.md) |
| Side quest: bridge assays, beat r = 0.17 | [H31](H31-buenrostro-bridge/hypothesis.md), [H37](H37-graph-assay-bridge/hypothesis.md) |
| Interpretability and 3D visualisation | [H22](H22-boltz-cofolding/hypothesis.md), [H24](H24-hairpin-anatomy/hypothesis.md) |
| "What is a good benchmark in this case?" | [H32](H32-replicate-noise-ceiling/hypothesis.md) + the axis table below |
| "No splits are provided" | [H25](H25-design-class-split/hypothesis.md), [H36](H36-outer-shell-axis/hypothesis.md), [H14](H14-cluster-strictness/hypothesis.md), [H23](H23-aptamer-side-only/hypothesis.md) |
| "A regressor trained on the data alone is a good baseline" | [H01](H01-baseline/hypothesis.md), [H26](H26-length-suffix-confound/hypothesis.md) |
| Computational limits, to be presented at the pitch | the `tier` and `cost` columns below |

**Six hypotheses were retired** (H03, H08, H09, H11, H17, H20) — all of them degenerate once the
protein side has only three members. **Nine were rewritten** (H01, H02, H05, H06, H07, H10, H12,
H13, H14, H22, H23); each carries a `## Revised on the reveal` section saying what changed and why.
Every result recorded before this date was on synthetic k-mer-additive data and is **void**.

## Split axes

The prep axis set (`random` / `unseen_aptamer` / `unseen_protein` / `unseen_both`) assumed a
two-sided interaction matrix. With three proteins it does not apply. The replacement:

| axis | holds out | hypothesis that owns it |
|---|---|---|
| `random` | nothing — the flattering split, reported only as a leak reference | — |
| `unseen_site` | whole `aptamer_id`s (97% of rows share a site with another row) | — |
| `unseen_cluster` | sequence neighbourhoods, radius 1–4 edits | [H14](H14-cluster-strictness/hypothesis.md) |
| `unseen_design_class` | whole design families — the strongest leak in the file | [H25](H25-design-class-split/hypothesis.md) |
| `outer_shell` / `inner_shell` | by distance from the wild type (18% within 4 edits) | [H36](H36-outer-shell-axis/hypothesis.md) |
| `lopo_pp7` / `lopo_ms2` / `lopo_qb` | one protein entirely — the only honest unseen-protein test | [H29](H29-leave-one-protein-out/hypothesis.md) |

## Layout

```
H24-hairpin-anatomy/
├── hypothesis.md      frontmatter (patch, status, requires, falsified_if) + the formal claim
├── for-biologist.md   what this asks about the molecules, and what either answer would mean
├── for-engineer.md    what changes in the pipeline, how to measure it, what confound to watch
└── results.md         resolution + numbers, generated from runs/log.csv
```

## Status lifecycle

| status | meaning | runs by default? |
|---|---|---|
| `proposed` | written down, not yet chosen | no — needs `--allow-proposed` |
| `validated` | reviewed by a human and selected to run | **yes** |
| `tested` | run, results in `results.md` | **yes** |
| `rejected` | not realistic, not worth the hours, or retired on the reveal | no |

The status lives **only** in each `hypothesis.md` frontmatter. `arny.run` enforces it, and this
index is generated from it (`python scripts/hyp_index.py`). There is deliberately no second file
to drift out of sync.

## Running

```bash
python -m arny.run --hyp H24 --axis all --seeds 0,1,2       # one hypothesis, every axis
python -m arny.run --hyp H24,H26,H28 --axis unseen_cluster  # a combination; patches apply in order
python -m arny.run --hyp H33 --allow-proposed               # exploratory shot at a proposed one
python -m arny.report --matrix                              # the ablation table
python -m arny.report --compare <run_a> <run_b>             # paired bootstrap, the only honest ranking
```

## Protocol

1. **Two baselines, not one.** Every gain is quoted against **H01** (k-mers + physchem) *and*
   **H26** (`site_length` + `suffix` + `mfe`). A feature that beats H01 and not H26 has
   discovered length.
2. **Singles first.** Every hypothesis against both baselines on identical folds, >= 3 seeds.
3. **Greedy forward stacking.** Add the best survivor, re-measure, repeat while the CI excludes 0.
4. **Leave-one-out** on the final stack, to catch members that stopped contributing.
5. **Paired bootstrap on shared test rows.** Mean differences are not evidence.
6. **Per-protein ρ on every result**, never only the pooled number — the three label scales differ
   by 3× (sd 9.9 / 20.9 / 33.1), so a pooled metric is close to a Qβ metric. See
   [H28](H28-per-protein-standardize/hypothesis.md).
7. **Every ρ read against the 0.87 ceiling**, with its own CI. See
   [H32](H32-replicate-noise-ceiling/hypothesis.md).
8. **Re-run H02 (shuffled labels) after any change to splits or features.** On this dataset the
   label-leak candidates are concrete: `design_class`, the three `edit_dist_*` columns, and
   `replicate_group`.

> **First hour, in this order:** H01 and H02 on the real data (is the rig sound?), then H26 (what
> is the floor?), then H25 and H36 (how far does the floor fall on an honest split?). Nothing else
> is interpretable until those four numbers exist.

<!-- generated: scripts/hyp_index.py -- do not edit below -->

39 hypotheses: **6** validated · **27** proposed · **6** rejected

| id | hypothesis | status | tier | cost | config patch |
|---|---|---|---|---|---|
| [H01](H01-baseline/hypothesis.md) | Baseline: k-mers + physchem into CatBoost | **validated** | A | seconds | _(none — baseline)_ |
| [H02](H02-shuffled-labels/hypothesis.md) | Negative control: shuffled labels must score zero | **validated** | A | seconds | `data.shuffle_labels=True` |
| [H06](H06-rank-transform/hypothesis.md) | Rank-transforming rscore beats raw values | **validated** | A | seconds | `data.y_transform=rank` |
| [H10](H10-rna-fm-embeddings/hypothesis.md) | RNA-FM specifically: does the original RNA language model transfer? | **validated** | A | ~2 min GPU for 9,850 seqs, then cached | `features.rna_embedding=rnafm` |
| [H14](H14-cluster-strictness/hypothesis.md) | The leakage gap survives a stricter clustering threshold | **validated** | A | seconds | `split.aptamer_cluster_dist=2` |
| [H23](H23-aptamer-side-only/hypothesis.md) | The site alone explains most of the signal | **validated** | A | seconds | `features.protein_physchem=False`, `features.protein_kmer=False`, `features.rbp_onehot=False` |
| [H04](H04-ridge-vs-gbdt/hypothesis.md) | A linear model is enough: the landscape is additive | proposed | A | seconds | `model.name=ridge` |
| [H05](H05-rna-structure/hypothesis.md) | Thermodynamics beyond the supplied MFE | proposed | A | minutes (CPU) | `features.rna_structure=True` |
| [H07](H07-longer-kmers/hypothesis.md) | On a 20-nucleotide site, a long k-mer is memorisation | proposed | A | seconds | `features.rna_kmer_k=[3, 4, 5]` |
| [H12](H12-latent-affinity/hypothesis.md) | Latent affinity behind a monotone response, fitted per protein | proposed | B | ~10 min GPU | `model.name=latent_affinity` |
| [H13](H13-drop-censored/hypothesis.md) | Dropping the unresolved rows beats keeping them | proposed | A | seconds | `data.drop_unresolved=True`, `data.winsorize=[-20, 50]` |
| [H15](H15-model-capacity/hypothesis.md) | The baseline is under-fitting | proposed | A | ~minutes | `model.depth=8`, `model.iterations=2000` |
| [H16](H16-cnn-deepbind/hypothesis.md) | A DeepBind-style CNN beats bag-of-k-mers | proposed | B | ~10 min GPU + ~2h to build | `model.name=cnn` |
| [H18](H18-ensemble-zscore/hypothesis.md) | A heterogeneous ensemble is the cheapest real gain | proposed | B | free once members exist | `model.name=ensemble` |
| [H19](H19-epistasis-head/hypothesis.md) | Pairwise interaction terms capture epistasis | proposed | B | ~2h build + ~1h GPU | `model.name=epistasis` |
| [H21](H21-rbm-aptamer/hypothesis.md) | An RBM scores and generates aptamers | proposed | B | 1-2 CPU-hours + build | `model.name=rbm` |
| [H22](H22-boltz-cofolding/hypothesis.md) | Co-fold a handful of pairs for interpretation, not for features | proposed | C | ~2-4 GPU-hours for ~30 pairs | `features.structure_contacts=False`, `report.cofold_panel=True` |
| [H24](H24-hairpin-anatomy/hypothesis.md) | Hairpin anatomy, not sequence, carries specificity | proposed | A | minutes (CPU) | `features.rna_anatomy=True` |
| [H25](H25-design-class-split/hypothesis.md) | design_class is the leak: splitting by it collapses the score | proposed | A | seconds | `split.axis=unseen_design_class` |
| [H26](H26-length-suffix-confound/hypothesis.md) | A length + suffix + mfe model is the baseline everything must beat | proposed | A | seconds | `features.trivial_only=True` |
| [H27](H27-binder-plus-magnitude/hypothesis.md) | The label is two phenomena: classify the binder, then regress the strength | proposed | A | minutes | `model.name=two_part`, `loss.name=hurdle` |
| [H28](H28-per-protein-standardize/hypothesis.md) | Pool the three proteins only after per-protein standardisation | proposed | A | seconds | `data.y_transform=zscore_per_protein` |
| [H29](H29-leave-one-protein-out/hypothesis.md) | Leave-one-protein-out is the only honest unseen-protein test, and homology sets its difficulty | proposed | A | minutes | `split.axis=lopo_qb` |
| [H30](H30-site-quality-decomposition/hypothesis.md) | Shared site quality plus a per-protein residual — the right two-tower for three proteins | proposed | B | ~2h build + minutes | `model.name=site_plus_protein` |
| [H31](H31-buenrostro-bridge/hypothesis.md) | Pretrain on in-vitro MS2 affinity, predict the in-vivo screen | proposed | B | ~3-4h build + ~1h GPU | `data.pretrain=buenrostro2014`, `model.name=transfer` |
| [H32](H32-replicate-noise-ceiling/hypothesis.md) | Report every score against the replicate-derived ceiling, and weight rows by their noise | proposed | A | minutes | `eval.attenuation_correct=True`, `data.row_weights=replicate_precision` |
| [H33](H33-graph-representation/hypothesis.md) | A base-pair graph makes a 19 nt and a 25 nt site the same object | proposed | B | ~4h build + ~30 min GPU | `model.name=gnn`, `features.rna_graph=True` |
| [H34](H34-orthogonal-design-round/hypothesis.md) | Design orthogonal sites and state what would falsify them | proposed | B | ~2h on top of a frozen model | `model.name=design_search` |
| [H35](H35-rna-lm-choice/hypothesis.md) | Which RNA language model, and does any of them survive a 20-nucleotide input? | proposed | A | ~30 min GPU each, then cached | `features.rna_embedding=rinalmo` |
| [H36](H36-outer-shell-axis/hypothesis.md) | Distance from the wild type does not predict, but it defines the hardest split | proposed | A | seconds | `split.axis=outer_shell` |
| [H37](H37-graph-assay-bridge/hypothesis.md) | One graph, one edge type per assay — the bridge as an architecture | proposed | C | ~6h build + ~1h GPU | `model.name=hetero_gnn`, `features.rna_graph=True`, `data.pretrain=buenrostro2014` |
| [H38](H38-conditioned-generators/hypothesis.md) | Protein-conditioned generators propose, our model filters | proposed | B | ~3h build + ~1h GPU | `model.name=design_search`, `design.proposer=rnaflow|rna_bang|grnade` |
| [H39](H39-folding-as-a-term/hypothesis.md) | Folding thermodynamics as a term in the model, not a column in the table | proposed | B | ~2h build + minutes (CPU) | `model.name=folding_gated`, `features.rna_structure=True` |
| [H03](H03-protein-side-only/hypothesis.md) | The protein side alone explains most of the signal | ~~rejected~~ | A | seconds | `features.rna_kmer=False`, `features.rna_physchem=False`, `features.rna_structure=False`, `features.protein_physchem=True` |
| [H08](H08-protein-kmers/hypothesis.md) | Protein sequence adds over bulk physico-chemistry | ~~rejected~~ | A | seconds | `features.protein_kmer=True` |
| [H09](H09-plate-artifact/hypothesis.md) | Plate position predicts brightness (a gain here is bad news) | ~~rejected~~ | A | seconds | `features.plate_features=True` |
| [H11](H11-esm2-embeddings/hypothesis.md) | A protein language model helps on the protein side | ~~rejected~~ | A | ~minutes GPU, then cached | `features.protein_embedding=facebook/esm2_t12_35M_UR50D` |
| [H17](H17-two-tower-interaction/hypothesis.md) | A two-tower model with an interaction head is the real test of M7 | ~~rejected~~ | B | ~4h to build, ~10 min GPU | `model.name=two_tower` |
| [H20](H20-protein-electrostatics/hypothesis.md) | Electrostatics on a predicted protein structure | ~~rejected~~ | B | ~min/protein + build | `features.protein_electrostatics=True` |
