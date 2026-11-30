"""arny -- InterfaceHack pipeline: aptamer x protein -> autorepressor brightness.

Layout
------
config.py   base config + dotted-key patching + config hashing (the hypothesis mechanism)
data.py     load/profile the pair table, drop ground-truth columns
splits.py   the four generalization axes, cluster-aware
features.py feature blocks (rna kmer / rna struct / protein physchem), cached per unique sequence
metrics.py  spearman/pearson/rmse, paired bootstrap, replicate ceiling
models.py   M0 (gbdt on features) and the latent-affinity circuit model (M7)
run.py      one run = config + split axis + seed -> metrics row in runs/log.csv
"""
__all__ = ["config", "data", "splits", "features", "metrics", "models"]
