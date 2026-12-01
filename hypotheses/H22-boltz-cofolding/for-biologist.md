# H22 — for a biologist

A co-folding model takes a protein sequence and an RNA sequence and predicts the shape of the complex they form — where the RNA sits in the protein's grip, which bases touch which residues.

This was ruled out before the data arrived, on cost: 25,063 pairs through a structure predictor is tens of GPU-hours for a feature pipeline, during a two-day event. That arithmetic has changed, because the dataset turned out to have **three proteins and 14–27 nucleotide RNAs**, Boltz-2 is on the organisers' own resource list with MIT weights, and interpretability and 3D visualisation are a scored path with VR equipment on site.

So it comes back with a different job. Not thirty thousand pairs for features — **about thirty pairs for understanding**: the three wild-type complexes, the two known cross-binders, the strongest and weakest variant of each protein, and whatever we propose in H34. If our model says MS2's bulge is load-bearing and PP7's is not, a structure where you can *see* that is worth more to a jury than another column in an ablation table.

**The honesty constraint is severe and comes from the organisers themselves.** The problem statement opens by saying co-folding models "remain very limited once an RNA is involved". So we validate on the three wild-type complexes first, where the anatomy is published and crystal structures exist. If those come out wrong, nothing else gets shown. And the confidence scores — pTM, ipTM, PAE — are confidence in a predicted shape. They are **not** probabilities of binding, and must never be presented as if they were.
