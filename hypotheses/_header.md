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
