# H08 — for a biologist

Right now the protein is described only in bulk: how charged it is, how big, how
hydrophobic. That is a coarse sketch of a molecule whose binding behaviour depends on which
residues sit in the pocket.

Counting amino-acid pairs gives a slightly finer description — it starts to capture
composition patterns associated with RNA-binding, such as arginine- and lysine-rich
patches that grip the phosphate backbone.

The danger is specific and serious: if the dataset has only a few dozen distinct proteins,
any sufficiently detailed protein description simply labels *which protein this is*. The
model then looks better while having learned nothing transferable — and it will fail on the
unseen-protein axis, which is exactly the axis the judges care about.
