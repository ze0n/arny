# H02 — for a biologist

This is the experiment's blank. We take the real aptamers and the real proteins, then
deliberately scramble which brightness value belongs to which pair. The biology is destroyed;
only the shape of the data survives.

A model trained on this must be unable to predict anything, exactly as a well-designed assay
must read nothing when you leave out the key reagent. If it still "predicts" brightness, the
model is reading something that is not biology — a plate position, a row index, a duplicated
sequence that appears in both training and test.

Run it after every change to how we split or featurise the data. It is cheap, and it is the
only thing standing between you and presenting a leak as a discovery.
