# notebooks

Two debug notebooks against the real `arny` modules — not copies of the pipeline, the pipeline
itself. If a notebook disagrees with `python -m arny.run`, that disagreement is a bug.

| | |
|---|---|
| [`01-explore.ipynb`](01-explore.ipynb) | data, label, replicates, plate artifact, near-duplication, the four split axes, RNA secondary structure, features, predictions, paired comparison. **Read-only** — writes nothing anywhere. |
| [`02-train-pipeline.ipynb`](02-train-pipeline.ipynb) | config → data → split → features → fit → predict → evaluate, one stage per cell, plus reproducing a logged row, the negative control, an in-process sweep, and MLflow. |

```bash
source scripts/env.sh
jupyter lab notebooks/
```

## The convention that matters

**Notebooks must not contaminate the experimental record.** `02` therefore defaults to
`APPEND_TO_LOG = False`, `MLFLOW_ON = False`, and `MLFLOW_EXPERIMENT = "interfacehack-notebook"`.
A row appended from a notebook has no `runs/configs/` entry and no `runs/preds/` file, so it can
be neither replayed nor bootstrapped against. `python -m arny.run` is the way to record a result.

## Outputs are stripped before commit

Output stripping is manual (see `.gitignore`). Before committing a notebook you have run:

```bash
jupyter nbconvert --clear-output --inplace notebooks/*.ipynb
```

To check a notebook still executes after changing `src/arny/`, run it somewhere harmless:

```bash
jupyter nbconvert --to notebook --execute --output-dir /tmp/nbcheck notebooks/01-explore.ipynb
```

## Why these exist

Every bug this project has hit produced **a plausible number with no error**: a `dirty` flag that
could never reach 0, a feature cache that served the wrong features, an ablation table that
averaged two code versions into one cell. None raised an exception; all three would have been
caught by looking at an intermediate. So each section states the specific failure it detects, and
the cheap invariants are `assert`ed rather than described.
