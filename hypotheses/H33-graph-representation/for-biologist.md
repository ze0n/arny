# H33 — for a biologist

Sites in this library are 14 to 27 nucleotides long. To a sequence model a 19-mer and a 25-mer are different-shaped inputs, and position 7 means something different in each. To a biologist they are the same object: a hairpin with a lower stem, a bulge, an upper stem and a loop.

The problem statement puts the key sentence plainly: *"The positions that decide the outcome sit far apart in the sequence and next to each other in the fold."* A base pair joins position 3 to position 22. In a graph that is one edge. In a sequence model it is nineteen positions of attention span to be learned from 9,850 examples.

This is also the natural object for the design quest — you can reason about mutating *the closing pair of the upper stem* rather than *position 14*.
