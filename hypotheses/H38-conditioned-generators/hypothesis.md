---
id: H38
title: "Protein-conditioned generators propose, our model filters"
status: proposed          # proposed | validated | rejected | tested
tier: "B"
cost: "~3h build + ~1h GPU"
patch:
  model.name: design_search
  design.proposer: rnaflow|rna_bang|grnade
requires:
  - model.name
  - design.proposer
falsified_if: >
  candidates from the conditioned generators score no better under held-out models than anatomy-grammar mutants from H34 -- the generators carry no usable knowledge of these coat proteins
---
# H38 — Protein-conditioned generators propose, our model filters

**Claim.** RNAFlow and RNA-BAnG generate RNA conditioned on a **protein**; gRNAde does inverse folding on a 3D RNA backbone. Used as candidate proposers, with our assay-trained model as the filter, they should produce orthogonal site candidates that beat H34's anatomy-grammar mutants — more diverse in sequence at equal predicted strength.

**Why it might be false.** These are general protein–RNA models and MS2 is one of the most-studied RNA–protein complexes in existence. A candidate that scores well may be a memorised MS2 operator rather than a design. The diversity they offer may also be the wrong kind: sequences unlike anything in the assay are sequences our filter cannot score honestly.

**What we measure.** Candidates from each proposer versus H34's grammar mutants, matched on predicted strength, compared on: pairwise edit distance within the panel, distance to the nearest training cluster, and predicted orthogonality (one protein high, two low). Then the memorisation check — distance from every candidate to the three wild-type sites, reported per candidate. A panel of near-wild-types is a retrieval result, not a design.

**Falsified if:** candidates from the conditioned generators score no better under held-out models than anatomy-grammar mutants from H34 -- the generators carry no usable knowledge of these coat proteins

**Judging criterion it serves.** **Originality** and the **Design** direction — three of the seven models in the organisers' resource table are protein-conditioned generators, and the first pass of this registry used none of them.

## Status

`proposed` — see [results.md](results.md). Statuses: `proposed` (written down, not yet
chosen) → `validated` (selected to run) → `tested` (run, results recorded), or `rejected`
(not realistic, or not worth the hours).

Only `validated` and `tested` run by default; `--allow-proposed` forces an exploratory shot.

## Read next

- [for-biologist.md](for-biologist.md) — what this asks about the molecules
- [for-engineer.md](for-engineer.md) — what changes in the pipeline
