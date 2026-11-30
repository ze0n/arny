# H03 — for a biologist

Some proteins are simply stickier than others, or express better, or sit in a brighter
part of the dynamic range. If so, you can "predict" brightness decently well by saying
nothing about the aptamer at all — just report that protein's average.

This is the single most important sanity check in the whole list. If this scores highly,
then a model that looks impressive may be doing nothing more than recognising the protein,
and the thing we actually care about — *which aptamer binds which partner* — is barely
being learned at all.

Biologically it also flags a confound we already suspect: proteins that do not express look
identical to proteins that bind nothing. Both read bright for every aptamer. Separating them
needs an expression control, which is a question for the organisers, not for the model.
