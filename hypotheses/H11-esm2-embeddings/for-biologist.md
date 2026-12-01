# H11 — for a biologist

ESM-2 is to proteins what RNA-FM is to RNA: a model that has read enough sequences to have
an internal sense of what proteins look like, which residues co-vary, and what folds.
Its embeddings routinely beat hand-made descriptors on protein property tasks.

Whether that helps *here* is a sharper question, because what we need is not "what does this
protein look like" but "how does it grip RNA". ESM-2 was never shown an RNA molecule.

The test that matters is the unseen-protein axis. A gain there means the representation
genuinely transfers to proteins the model has never been trained on — which is the capability
the organisers framed the whole problem around. A gain only on random splits means we have
re-labelled the proteins we already knew.
