# H13 — for a biologist

Some pairs read at the very bottom or very top of the assay's range. You know the pair is
"very tight" or "very weak" but not how tight or how weak — the measurement is censored.

The easy response is to throw those rows away. The objection is that they are not random
rows: they are the strongest and weakest binders in the library, which are precisely the
ones a design campaign cares about. Deleting them makes the metric look cleaner while
removing the biology you were trying to learn.

This hypothesis and H12 are the two answers to the same problem — delete the hard cases, or
model why they are hard. Running both makes the trade-off explicit rather than assumed.
