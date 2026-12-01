# H37 — for an engineer

**The most expensive thing in the registry, and it depends on two others.** Build H33 (the single-assay graph) and H31 (the Buenrostro mapping) first; this is their composition, and neither prerequisite is free. If H33 fails to beat H24's GBDT, do not build this.

Schema: heterogeneous graph with node types `{nucleotide, site, protein}`; edge types `{backbone, base_pair, measured_invivo, measured_invitro}`. Site nodes pool their nucleotides; measurement edges carry the target. A relational GNN (RGCN or HGT) in PyTorch Geometric; per-edge-type output heads so the two assays keep separate scales.

**Three ways this leaks, and the third is subtle.** (1) The MS2 wild type and its literature variants are in both datasets — cluster across the union before splitting. (2) Message passing over measurement edges can carry a test site's own label to itself through a two-hop path; use neighbour sampling that excludes the target edge, and verify with H02 on the graph. (3) A site that appears in both assays gives the model two views of the same molecule, so holding it out of the in-vivo test while keeping its in-vitro edge is a partial leak — decide whether that is the experiment you want, and say which.

TuringDB is on site and this is precisely their use case. Ask them before building the schema, not after.
