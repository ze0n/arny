# H36 — for a biologist

One might expect that the more you mutate a binding site away from the natural one, the worse it binds. In this library that is barely true: the rank correlation between a variant's distance from its own wild type and its `rscore` is 0.064 for PP7, −0.12 for MS2, 0.066 for Qβ. Essentially nothing.

That is itself worth a slide, and it is consistent with the biology in the problem statement: stem mutations that preserve pairing are tolerated, loop and bulge mutations abolish binding. Seven mutations in the stems can leave a site working; one in the bulge can kill it. Counting mutations therefore measures almost nothing, and *where* they fall measures everything — which is the argument for H24.

But distance still matters for a different purpose. The median variant is 7 mutations from its wild type and only 18% of rows are within 4. If a model trained near the wild types can predict the far shell, it has learned the rules rather than the neighbourhood. That is the regime a designer works in.
