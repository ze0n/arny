# H25 — for a biologist

This library was not sampled from nature. Somebody sat down and made 48 families of variants: *break a stem pair*, *preserve a stem pair*, *lengthen the loop*, *delete one base of the bulge*, and then *combinations of the above*. Within a family the sequences differ by one or two bases on purpose.

So if a random split puts `pp7_Stem_notGC_041` in training and `pp7_Stem_notGC_042` in test, the model is not generalising; it is doing a lookup with a typo. A score obtained that way tells a biologist nothing about whether the model would rank a hairpin they designed tomorrow.

Holding out whole families asks a sharper question: *having seen what breaking a stem does, can you predict what shortening a loop does?* That is the question a designer actually has.
