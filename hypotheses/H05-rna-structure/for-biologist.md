# H05 — for a biologist

An RNA aptamer is not a string; it folds back on itself. A binding motif that is locked
inside a stem is physically unavailable to the protein, however perfect its sequence. Two
aptamers with the *same* motif can therefore behave completely differently depending on
whether that motif sits in a loop or is base-paired away.

This is the one feature family in the whole list with a real mechanistic prior behind it,
and it is cheap: ViennaRNA computes the minimum free energy structure, the full ensemble
free energy, and the probability that each base is unpaired, in milliseconds per sequence.

The ablation — same model, with and without structure — is a presentable scientific result
on its own, whichever way it comes out. "Accessibility matters" and "accessibility does not
matter in this library" are both worth a slide.
