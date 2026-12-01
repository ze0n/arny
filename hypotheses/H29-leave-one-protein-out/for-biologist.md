# H29 — for a biologist

MS2 and Qβ are both coliphages and their coat proteins are homologous. PP7 infects *Pseudomonas* and its coat protein is the outsider. The three are also not orthogonal: QCP has measurable affinity for the MS2 wild-type site, and MCP binds the Qβ site.

So there is a prior on the transfer matrix before we fit anything. Train on MS2+PP7 → Qβ should beat train on MS2+Qβ → PP7. If our model shows the reverse, or shows no difference at all, it is not using protein information — it is predicting the *site's* general bindability, which is H30's hypothesis and a legitimate but weaker claim.

What could actually transfer? The anatomy preference. PCP wants a long upper stem and no bulge; MCP wants a short stem and a mandatory bulge. If the model encodes a protein by *what shape it likes* rather than by a one-hot index, there is something to carry across.
