# H33 — for an engineer

Nodes: 14–27 per site, features `(one-hot base, paired?, element label from H24, distance from the loop)`. Edges: backbone adjacency and base pairs read off the supplied dot-bracket, as two edge types. Graph-level readout → `rscore`, conditioned on `rbp`.

A 3-layer GINE or a small relational GCN in PyTorch Geometric. 9,850 graphs of ≤27 nodes is a minutes-scale training run — the cost is entirely build and plumbing.

**Build H24 first.** It supplies the element labels this needs as node features, and it is the baseline that decides whether the GNN earned its hours. If H24's GBDT matches the GNN, that is a legitimate and presentable negative result — "the graph's information fits in four numbers" — and negative results count fully here.

TuringDB is on site for the graph infrastructure. An hour of asking them beats four hours of building alone.

---

**Downstream.** If this beats H24, **H37** is the reason it was worth building: the same graph with one edge type per assay, which is the organisers' route to combining in-vivo and in-vitro measurements through shared structure rather than through a shared label. Build the schema with that extension in mind — node and edge types named now cost nothing and save a rewrite later.
