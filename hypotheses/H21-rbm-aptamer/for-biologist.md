# H21 — for a biologist

An RBM learns the statistical structure of a set of sequences: which motifs recur, which
positions co-vary. Two things fall out. It can *score* a new aptamer by how typical it looks
for the binders, and it can *generate* new ones by sampling from what it learned.

That second capability is what distinguishes this from everything else in the list. A
predictor tells you how good a sequence is; a generator proposes sequences you have not
seen. For a hackathon judged on originality and insight, having a design panel rather than
only a leaderboard number is a different kind of submission.

One judge on this panel co-authored the canonical papers on exactly this — RBMs on SELEX
aptamers, and RBM-designed RNA switches. This hypothesis is pointed directly at that.
