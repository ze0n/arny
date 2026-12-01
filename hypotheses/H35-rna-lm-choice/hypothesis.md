---
id: H35
title: "Which RNA language model, and does any of them survive a 20-nucleotide input?"
status: proposed          # proposed | validated | rejected | tested
tier: "A"
cost: "~30 min GPU each, then cached"
patch:
  features.rna_embedding: rinalmo
requires:
  - features.rna_embedding
falsified_if: >
  no RNA language model beats H24's anatomy features on any axis -- pretrained sequence representations do not transfer to 14-27 nt designed hairpins
---
# H35 — Which RNA language model, and does any of them survive a 20-nucleotide input?

**Claim.** RNA-FM, RiNALMo and RibonanzaNet were pretrained on long ncRNA and mRNA, and our inputs are 14–27 nt. The choice of model therefore matters more than usual, and RibonanzaNet — which predicts per-nucleotide chemical reactivity, i.e. accessibility — should transfer best, because its output quantity is the one that gates binding here.

**Why it might be false.** All three may fail for the same reason: a 20-mer gives a transformer almost no context, and the pretraining distribution contains nothing like a designed phage operator. The organisers' own warning applies — "the outputs are the thinnest part of a pretrained model" — so the useful representation may be in an intermediate layer, or nowhere.

**What we measure.** Four arms on identical folds: no embedding, RNA-FM, RiNALMo, RibonanzaNet reactivity. Report per-axis, and separately report whether each helps *more* on `outer_shell` than on `random` — imported knowledge should help most where the training data is least relevant.

**Falsified if:** no RNA language model beats H24's anatomy features on any axis -- pretrained sequence representations do not transfer to 14-27 nt designed hairpins

**Judging criterion it serves.** **Originality** — the problem statement's first named route to outside information, with the explicit instruction to "look under the hood, since the outputs are the thinnest part of a pretrained model."

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
