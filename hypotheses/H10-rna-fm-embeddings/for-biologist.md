# H10 — for a biologist

RNA-FM was trained the way a language model for English is trained: hide a nucleotide, predict it from its neighbours, across millions of non-coding and messenger RNA sequences. Nobody told it about base pairing or about protein binding. What it learns anyway is which positions constrain which — which amounts to structure and evolutionary pressure.

The hope is that this knowledge, imported from sequences that have nothing to do with phage coat proteins, makes our 9,850 hairpins easier to tell apart than counting their k-mers does. That is precisely the challenge the organisers set: *can function prediction be enhanced by drawing on information from outside the assay?*

The reason it might not work here is size. RNA-FM reads transcripts hundreds to thousands of bases long. Our sites are **14 to 27** bases, cut out of a reporter construct — and they were *designed* by somebody in a lab rather than selected over evolutionary time, so there is no conservation signal in them to recover. A model whose whole skill is reading evolutionary constraint may have nothing to say about a sequence that was typed.

That negative result would be worth stating plainly, and the organisers have said negative results count fully. **H35** turns it into a proper comparison — RNA-FM against RiNALMo against RibonanzaNet, and from which layer.
