# H17 — for a biologist

Binding is not a property of an aptamer or of a protein — it is a property of the *pair*.
A model that simply lists both sets of features side by side has to discover that fact from
scratch. A two-tower model builds it in: read the aptamer, read the protein, then explicitly
compute how the two representations interact.

This is the architecture the project's technical brief actually proposes, and it is the
honest rematch for H12. That model carried the right idea about the circuit's saturation but
the wrong body: a flat network over pasted-together features, with no mechanism for
interaction at all.

Keep the learned sigmoid link from H12 on top. The two pieces are separable, and testing
them together without testing them apart would leave you unable to say which one mattered.
