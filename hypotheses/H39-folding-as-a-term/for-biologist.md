# H39 — for a biologist

There is a difference between telling a model *this hairpin's folding energy is −5.2* and telling it *a hairpin that does not fold cannot be bound*. The first is a number among numbers, and a tree will use it however it likes. The second is a constraint on how binding works.

The biology behind the constraint: an RNA does not adopt one shape, it occupies an ensemble of shapes in thermal equilibrium. A coat protein recognises a particular anatomy — the right stem lengths, a bulge in the right place, an accessible loop. If the site only spends a third of its time in that anatomy, then a perfect loop sequence buys a third of the binding it would otherwise.

So folding and recognition are not two additive contributions, they **multiply**: how often is the shape right, times how good the grip is when it is. ViennaRNA gives us the first factor directly, as the fraction of the partition function in folds matching the target anatomy — which we can define, because H24 parses that anatomy.

The honest worry is that this library was designed to fold, so nearly every site may sit in its intended shape nearly all the time, and a term for "does it fold" would then be a term for a constant. That is a measurable question, and the distribution of `P_competent` across the library answers it before any model is fitted. Check it first — it is one histogram.
