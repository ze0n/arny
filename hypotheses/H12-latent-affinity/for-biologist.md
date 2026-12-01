# H12 — for a biologist

What we would like to know about a site is how tightly the protein grips it. What we measured is whether a cell dimmed when we induced that protein. Those differ, and the gap is not noise — it is other biology: whether the hairpin folded, whether the protein was expressed, whether the ribosome could reach the start codon regardless.

So instead of predicting the measurement directly, this hypothesis predicts a hidden quantity — call it grip — and then models how grip turns into the number we observed. The payoff is a scale that means something biological, and per-protein parameters that make the assay's own limits visible as parameters rather than hidden in the residuals.

**The shape of that mapping had to be rebuilt.** The plan written before the data arrived assumed a fluorescence readout with a floor and a ceiling: tight grip → dark cell → can't get darker; no grip → bright cell → can't get brighter. A curve saturating at both ends.

`rscore` does not behave like that. At the top there is a genuine limit — once repression is complete, more grip cannot show up in the number. At the bottom there is no limit at all: the value runs to −249, and a strongly negative value does not mean *no grip*, it means the reporter got **brighter** as the protein was induced. That is not weak binding; it is a different event altogether, and **H27** handles it as one. Here the link saturates at the top only, and leaves the bottom to H27.

There is also a fair objection to the whole framing: `rscore` is already a constructed, comparability-adjusted statistic, not a raw reading. Putting a biophysical link on top of it may be modelling the statistic's construction rather than any biology. Worth testing, worth saying.
