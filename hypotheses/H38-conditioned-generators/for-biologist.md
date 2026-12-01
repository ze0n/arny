# H38 — for a biologist

The design task is to propose hairpins that bind one coat protein and not the other two. Two ways to produce candidates:

**Mutate what we have** (H34). Take a known site, change bases within its anatomy so it still folds as intended, score the result. Safe, interpretable, and bounded — every candidate is a near-relative of something measured, which is also the limitation. A cassette needs sites that share *little* sequence with each other, and mutational neighbours of three wild types do not offer much of that.

**Ask a model that was trained to design RNA for a protein.** RNAFlow and RNA-BAnG take a protein as input and emit RNA sequences; gRNAde takes a 3D RNA shape and emits sequences that fold into it. None of them has seen our assay, which is the point — they bring outside knowledge of protein–RNA recognition in general.

This is the architecture behind the result in `docs/05`: generators supply enforced diversity, and a model trained on the actual assay does the filtering. The generators do not need to be right. They need to be *varied*, and wrong in different ways than our filter is.
