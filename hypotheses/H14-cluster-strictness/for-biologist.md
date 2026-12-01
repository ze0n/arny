# H14 — for a biologist

The organisers were explicit: *"A random split over rows will flatter you."* 97% of rows share their RNA site with another row, because each site was measured against up to three proteins. Splitting by `aptamer_id` fixes that much.

It does not fix the deeper problem. This library was built by mutating three wild-type hairpins — break a stem pair, lengthen the loop, delete one base of the bulge, then combine. So neighbouring sequences in the file differ by one or two bases *on purpose*. Holding out one site while keeping its near-twin in training still measures interpolation, not generalisation.

Holding out whole neighbourhoods asks the question a designer has: *given what you have seen, can you score a hairpin you have never seen anything like?*

**The radius had to shrink by a factor of four.** The prep plan used clustering radii of 8 and 4 edits, sized for ~80-nucleotide aptamers selected from a random library. These sites are 14 to 27 nucleotides long, and the median variant is only **7 edits from its own wild type** — so a radius of 8 would collapse most of the library into a single cluster and the "split" would hold out almost everything or almost nothing. The meaningful ladder here is 1, 2, 3, 4.

One check to run alongside: these clusters may simply be rediscovering `design_class`, since the families *are* mutation neighbourhoods. If the two agree, **H25** is the better-motivated split and we should keep one of them, not report both as independent evidence.
