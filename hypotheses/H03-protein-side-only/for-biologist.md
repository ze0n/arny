# H03 — for a biologist

Some proteins are simply stickier than others, or express better, or sit in a brighter part
of the assay's range. If so, you can 'predict' brightness quite well while knowing nothing
at all about the aptamer — just recognise the protein.

This is the single most important sanity check in the list. If it scores highly, then an
impressive-looking model may be doing little more than identifying its partner, and the
thing we actually care about — *which aptamer binds which protein* — is barely being learned.

It also exposes a confound we already suspect: a protein that does not express looks
identical to one that binds nothing. Both read bright against every aptamer. Telling them
apart needs an expression control, which is a question for the organisers, not for a model.

Read it together with H23 (aptamer only) and H01 (both). Those three numbers split the
signal into 'protein', 'aptamer' and 'the pair' — and only the third is the actual problem.
