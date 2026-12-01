# Hypotheses

Each hypothesis is a **patch on the config dict**, never a code branch and never a copy of the
model file. That is the whole design: `H05 + H10 + H14` is a dict update, so combinations,
replays and ablations are free. Branches would need C(n,k) merges to test k of n together.

**Reproducibility is already handled by two columns in `runs/log.csv`:** `config_hash` says what
was switched on, `git_commit` says which code it ran against. To replay exactly:
`git checkout <sha>` then `--hyp <id>`. Nothing needs to be snapshotted into these folders.

> **The one rule that matters: commit before any run whose number you might show someone.**
> `dirty=1` means the SHA does not identify the code that ran. All 53 runs so far are dirty.

## Layout

```
H05-rna-structure/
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
| `rejected` | not realistic, or not worth the hours | no |

The status lives **only** in each `hypothesis.md` frontmatter. `arny.run` enforces it, and this
index is generated from it (`python scripts/hyp_index.py`). There is deliberately no second file
to drift out of sync.

## Running

```bash
python -m arny.run --hyp H05 --axis all --seeds 0,1,2     # one hypothesis, all four axes
python -m arny.run --hyp H05,H10,H14 --axis unseen_both   # a combination; patches apply in order
python -m arny.run --hyp H07 --allow-proposed             # exploratory shot at a proposed one
python -m arny.report --matrix                            # the ablation table
python -m arny.report --compare <run_a> <run_b>           # paired bootstrap, the only honest ranking
```

## Protocol

1. **Singles first.** Every hypothesis against `H01` on identical folds, >= 3 seeds.
2. **Greedy forward stacking.** Add the best survivor, re-measure, repeat while the CI excludes 0.
3. **Leave-one-out** on the final stack, to catch members that stopped contributing.
4. **Paired bootstrap on shared test rows.** Mean differences are not evidence; `unseen_protein`
   has a seed-to-seed sd of **0.126**, which swallows most reported "gains".
5. **Re-run H02 (shuffled labels) after any change to splits or features.**

> **Every result currently in these folders is from synthetic data**, generated to be
> k-mer-additive. That favours the GBDT baseline and gives representation models nothing extra to
> find. Treat all synthetic verdicts as provisional and re-measure on the real dataset.

<!-- generated: scripts/hyp_index.py -- do not edit below -->

23 hypotheses: **5** tested · **17** proposed · **1** rejected

| id | hypothesis | status | tier | cost | config patch |
|---|---|---|---|---|---|
| [H01](H01-baseline/hypothesis.md) | Baseline: k-mers + physchem into CatBoost | tested | A | seconds | _(none — baseline)_ |
| [H02](H02-shuffled-labels/hypothesis.md) | Negative control: shuffled labels must score zero | tested | A | seconds | `data.shuffle_labels=True` |
| [H09](H09-plate-artifact/hypothesis.md) | Plate position predicts brightness (a gain here is bad news) | tested | A | seconds | `features.plate_features=True` |
| [H10](H10-rna-fm-embeddings/hypothesis.md) | A pretrained RNA language model beats k-mers | tested | A | ~10 min GPU for 50k seqs, then cached | `features.rna_embedding=multimolecule/rnafm` |
| [H12](H12-latent-affinity/hypothesis.md) | Model the circuit's saturation instead of deleting it | tested | A | ~1 min GPU | `model.name=latent_affinity` |
| [H03](H03-protein-side-only/hypothesis.md) | The protein side alone explains most of the signal | proposed | A | seconds | `features.rna_kmer=False`, `features.rna_physchem=False`, `features.rna_structure=False`, `features.protein_physchem=True` |
| [H04](H04-ridge-vs-gbdt/hypothesis.md) | A linear model is enough: the landscape is additive | proposed | A | seconds | `model.name=ridge` |
| [H05](H05-rna-structure/hypothesis.md) | Secondary structure gates binding | proposed | A | minutes (CPU) | `features.rna_structure=True` |
| [H06](H06-rank-transform/hypothesis.md) | Rank-transforming brightness beats raw values | proposed | A | seconds | `data.y_transform=rank` |
| [H07](H07-longer-kmers/hypothesis.md) | Longer k-mers capture the real motif | proposed | A | seconds-minutes | `features.rna_kmer_k=[3, 4, 5, 6]` |
| [H08](H08-protein-kmers/hypothesis.md) | Protein sequence adds over bulk physico-chemistry | proposed | A | seconds | `features.protein_kmer=True` |
| [H11](H11-esm2-embeddings/hypothesis.md) | A protein language model helps on the protein side | proposed | A | ~minutes GPU, then cached | `features.protein_embedding=facebook/esm2_t12_35M_UR50D` |
| [H13](H13-drop-censored/hypothesis.md) | Deleting censored rows beats modelling them | proposed | A | seconds | `data.drop_censored=True` |
| [H14](H14-cluster-strictness/hypothesis.md) | The leakage gap survives a stricter clustering threshold | proposed | A | seconds | `split.aptamer_cluster_dist=4` |
| [H15](H15-model-capacity/hypothesis.md) | The baseline is under-fitting | proposed | A | ~minutes | `model.depth=8`, `model.iterations=2000` |
| [H16](H16-cnn-deepbind/hypothesis.md) | A DeepBind-style CNN beats bag-of-k-mers | proposed | B | ~10 min GPU + ~2h to build | `model.name=cnn` |
| [H17](H17-two-tower-interaction/hypothesis.md) | A two-tower model with an interaction head is the real test of M7 | proposed | B | ~4h to build, ~10 min GPU | `model.name=two_tower` |
| [H18](H18-ensemble-zscore/hypothesis.md) | A heterogeneous ensemble is the cheapest real gain | proposed | B | free once members exist | `model.name=ensemble` |
| [H19](H19-epistasis-head/hypothesis.md) | Pairwise interaction terms capture epistasis | proposed | B | ~2h build + ~1h GPU | `model.name=epistasis` |
| [H20](H20-protein-electrostatics/hypothesis.md) | Electrostatics on a predicted protein structure | proposed | B | ~min/protein + build | `features.protein_electrostatics=True` |
| [H21](H21-rbm-aptamer/hypothesis.md) | An RBM scores and generates aptamers | proposed | B | 1-2 CPU-hours + build | `model.name=rbm` |
| [H23](H23-aptamer-side-only/hypothesis.md) | The aptamer side alone explains most of the signal | proposed | A | seconds | `features.protein_physchem=False`, `features.protein_kmer=False`, `features.rna_kmer=True`, `features.rna_physchem=True` |
| [H22](H22-boltz-cofolding/hypothesis.md) | Co-folded structure contacts as features | ~~rejected~~ | C | tens of GPU-hours | `features.structure_contacts=True` |
