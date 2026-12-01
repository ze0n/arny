# H37 — for a biologist

The problem statement says this, and it is easy to read past:

> *"A graph is also a way to connect binding data from different measurements, since each assay can hang off the same structure as its own kind of edge."*

That is not a remark about graphs. It is a proposal about how to combine experiments, and it answers the objection that sinks naive assay merging.

The objection is this: an in-vitro affinity and an in-vivo repression score are not the same quantity, so averaging them, or training on their union, is incoherent — which is why the field's consensus is that function data from different experiments cannot be combined, and why the published agreement between these two particular assays is only r = 0.17.

The graph framing sidesteps it. Nobody claims the two numbers are comparable. What is shared is the **molecule**: the same hairpin, with the same stem and the same loop, appears in both experiments. So the structure is the common substrate, and each assay attaches to it as its own kind of edge, with its own scale and its own noise. Information crosses through the fold, not through the label.

That is a genuinely different claim from "pretrain on one, fine-tune on the other" (H31), and it is the more interesting one if it works.
