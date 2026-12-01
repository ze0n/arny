# H35 — for a biologist

A language model for RNA is trained the way one for English is: hide a letter, predict it, over millions of sequences. What it learns is which positions constrain which — which is to say structure and evolutionary pressure, without ever being told about either.

The catch here is scale. These models read transcripts hundreds to thousands of bases long. Our sites are 14 to 27 bases, cut out of a reporter construct, and designed by hand rather than selected by evolution. There is no conservation signal in a sequence somebody typed last year.

**RibonanzaNet is the interesting one.** It does not just embed; it predicts chemical mapping reactivity per nucleotide — experimentally, how exposed each base is. That is accessibility, and accessibility is precisely what decides whether a coat protein can reach a loop. Its output is a biophysical quantity rather than an abstract vector, which also makes it the one we could put on a slide.
