# H17 — for an engineer

**Knob does not exist yet.** Aptamer tower (reuse H16's conv stack or RNA-FM from H10),
protein tower (physchem or ESM-2 from H11), then a bilinear form `a^T W p` or a small
cross-attention block, then H12's learned sigmoid link.

**Run the ablation grid, not just the model:** {concat, bilinear} x {linear, sigmoid link}.
H12 is the (concat, sigmoid) cell and it lost by 0.0515 on unseen_aptamer. Without the other
three cells you cannot say whether the head or the link was at fault, and that distinction
is the actual scientific content here.

Highest-value item in Tier B. It is also the one most likely to run out of clock — build it
before the event if you build it at all.
