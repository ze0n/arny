> **⚠️ SUPERSEDED 2026-12-01.** Written before the problem statement was released, from the
> teaser page. The label is `rscore` and is **positive** with binding, not `brightness` inverse to
> it. The authority is `sources/data_set/README.md`. Read this doc for strategy, not for facts.

# 02 — Confirmed event facts (InterfaceHack, A51)

Status: **CONFIRMED** unless marked otherwise. Everything here comes from organizer-authored
material (event page, organizer emails, Marina's public LinkedIn announcement) rather than inference.
Inference and strategy live in `03-strategy.md`.

## Hard facts

| Item | Value | Source |
|---|---|---|
| Event name | **InterfaceHack** | Marina's LinkedIn post |
| Organizer | A51 | all |
| Supporters | **Claude** and **AWS Startups** | LinkedIn post |
| Dates | **1–2 December 2026** | email + post |
| Venue | Agoranov, 96bis Boulevard Raspail, 75006 Paris — on-site | organizer email |
| Part of | **BioWeek** | LinkedIn post |
| Team size | **2–5**, fixed on 1 December | organizer email |
| Admission | Competitive; "massive number of applications", "selected a small group" | LinkedIn post |
| Scientific goal | "Predict which molecules in the cell interact… Can we learn patterns of RNA–protein binding?" | LinkedIn post |
| Mentors | On-site | LinkedIn post |
| Compute | Shared compute per team + Claude API credits + AWS | email |
| Resources announced | Monday before the event (i.e. **Mon 30 Nov**) | email |
| Problem statement | **Revealed on the day**, not before | email |
| Judging criteria | **Revealed on the day**, not before | email |
| Submission | Per-team submission link; Google Drive for project submissions | email |
| Special feature | **Marc Baaden** VR molecular visualisation — participants can enter VR to interact with molecules | LinkedIn post |
| Consent form | Image rights + sharing your email with participants & jury — must be submitted before the event | email |
| Discord | `https://discord.gg/JtTTEktu6` (team formation before 1 Dec) | email |

## Schedule

**Tue 1 Dec** — 10:00 welcome coffee · 11:00 intro + **workshop** · 12:00 lunch, hacking starts ·
18:00 dinner, hacking continues late.
**Wed 2 Dec** — 09:00 breakfast + hacking · 12:00 lunch · **17:00 presentations** · 18:00 dinner ·
19:00 prizes · 20:00 drinks.

**Real build time is ~26 hours of wall clock, not 48.** Hacking starts at noon on day 1 and the
submission freeze is effectively ~16:30 on day 2. Minus sleep, call it **18–20 productive hours**.
The plan in `06-execution.md` is sized to that, not to 48.

## ⭐ CONFIRMED: the dataset and the task (from `a51tx.com/hackathon/resources`)

**Provenance:** `a51tx.com/hackathon/resources` is live and server-rendered; the *descriptions* are up
even though every download button still points at `#`. Verified by three independent fetches, the last
deliberately framed to invite "ABSENT" answers; all agreed on the wording below. The excerpts are
short (≤125 chars) because of a quoting limit on the fetch, not because the page is vague. **Open the
page yourself to confirm** — this is the fact everything else here rests on. The same text is *not* on
`/hackathon`, only on `/hackathon/resources`.

> The data is "**RNA aptamer sequences paired with protein sequences**", plus the measured
> **brightness of an autorepressor circuit** built from each pair. Brightness is the readout of
> interaction strength: "**a tight pair represses the circuit and the cell goes dim, a weak pair
> leaves it bright**."
>
> The task is to "**predict the brightness readout for pairs the dataset does not contain**."
>
> "**No splits are provided — choosing them is part of the problem.**"

**Judging criteria (stated, unweighted): originality · generalization · scientific rigor · insight.**
Note what is *absent*: leaderboard accuracy is not a listed criterion. "Generalization" is.

What this pins down:

| Question | Answer |
|---|---|
| Protein side fixed? | **No — both sides vary.** It is an aptamer × protein matrix. |
| Label | **Continuous brightness**, and **inversely** related to binding: low brightness = strong binder. |
| Label type | A **functional circuit readout in cells**, not a biophysical Kd. |
| Splits | **You design them. This is explicitly part of the graded problem.** |
| Metric | Not stated on the page; in the problem-statement PDF. |

Still not stated anywhere: number of pairs, sequence lengths, replicates, units, dynamic range.

### Everything else goes live 30 November

"Everything here goes live on 30 November." Currently placeholders (`#`):
dataset download · problem statement PDF · technical appendix · starter code and baselines
(repo with data loaders, an example split, a simple baseline) · AWS access + onboarding guide ·
community chat channel · schedule and venue map.

The technical appendix will list "protein and RNA foundation models, public protein–RNA datasets, and
physics-based scoring tools", with the caveat that "**nothing in it is required, and nothing in it is a
hint**."

**Action on 30 Nov:** download the dataset, read the problem-statement PDF (it holds the real judging
criteria and the metric), clone the starter repo, and complete AWS onboarding. Do not wait until the 1st.

### Third sponsor

Supporters are **Claude, AWS and TuringDB** — all three labelled "compute and AI credits". TuringDB
was not in the email; find out what it provides.

## The single most informative sentence the organizers have published

> "Behind this question, a very difficult search task: a combinatorially complete RNA-protein dataset
> for a protein and an RNA with 80 subunits would require synthesizing an amount of RNA heavier than
> planet Earth."

Unpack it:

- "**a** protein and **an** RNA with 80 subunits" → the framing is **one protein against an
  80-nucleotide RNA sequence space**, not a many-proteins × many-RNAs matrix.
- 4^80 ≈ 1.5 × 10^48 sequences; at ~26 kDa per 80-mer that is ~6 × 10^25 kg ≈ **10 Earth masses**.
  The arithmetic checks out, which means the number was computed deliberately. They are telling us
  the shape of the problem.
- The word they chose is "**search task**" — not "classification", not "benchmark".

**This is the central planning signal.** See `03-strategy.md` §1; it changes which half of the
RNA–protein literature is relevant and it is the main revision to the original brief.

## A51's stated company mission

> "We are building the RNA control layer for biology. By programming cells to grow stable, functional
> microvasculature, we overcome the primary bottleneck in regenerative medicine to make human
> modularity a reality."

Read together with the hackathon framing: A51 wants **designed RNA elements that control cells via
protein binding**. Prediction is the means; **design/search is the end**. A submission that produces
*new candidate RNA sequences* with calibrated confidence speaks their language more directly than one
that only reports an AUROC.

## ✅ RESOLVED by direct email from Viktor (28 Nov)

**Participation is confirmed for both days.** The reply came from **Viktor** — i.e.
**Viktor Wendelin Zahoransky, CTO & co-founder of A51, and one of the five judges**.

Asked whether the hackathon is "primarily an ML competition focused on prediction accuracy, or is
there also room for developing innovative tools and exploring broader approaches", he replied:

> "The hackathon will allow for a number of approaches to be taken, **including all approaches you
> list**."

**What this settles** (it was unknown #3 in `01-brief.md` §10):

- It is **not** an accuracy-only leaderboard contest. Tool-building and broader scientific approaches
  are explicitly sanctioned.
- The design-panel deliverable (`03-strategy.md` §3) and the split-matrix-as-contribution framing are
  therefore **safe bets, not gambles**.

**What it does not settle:**

- It does not rank the approaches, and it does not say a leaderboard is absent — "prediction accuracy"
  is listed as one legitimate route. It is a polite, inclusive answer; do not over-read it as "the
  metric doesn't matter". Treat the format as **mixed** until the problem-statement PDF lands on
  30 Nov.

**Relationship note, worth using.** Viktor replied personally and now knows the name. At the event
that is a natural opener with the CTO *and* a judge — and he is the right person to put the data
questions to (replicates, plates, assay protocol, protein oligomeric state). He also wrote that the
team has "been swamped with the hackathon organization": a seed-stage startup running its first event,
so **expect the starter repo and data to have rough edges**. That raises the value of arriving with a
working pipeline, not lowers it.

## Still unknown going in — resolve in hour 0

1. Exact assay behind the labels (RBNS? SELEX? MPRA? reporter? pulldown?), and what a label means.
2. Whether the protein side varies at all, or is fixed/few. **Decides the whole architecture.**
3. Label type: binary, enrichment ratio, read counts, Kd, ΔΔG.
4. Split protocol and official metric. Specifically: random split, or held-out by distance from
   training sequences?
5. Whether there is a **design round** (submit new sequences for scoring) — the "search task" phrasing
   hints at it. If yes, that is where the event is won.
5b. Whether a leaderboard exists at all, and if so whether it is public (overfittable) or scored once
   at the end. Viktor's reply confirms accuracy is *one* valid route but not the only one.
6. External pretrained models / external data: allowed or not?
7. Shape of the shared compute (see `07-compute.md`).

## Unresolved logistics

- ~~Confirmation of attendance~~ **DONE** — confirmed for both days, acknowledged by Viktor (A51 CTO).
- Consent form: not recorded as submitted. Required before the event.
- Teammate (protein engineer, K. E. Mironova — engineered binders, DARPins, scFv fusions, HER2
  targeting, phototoxic protein assays) is **not confirmed** as registered. Teams are 2–5, so there is
  room to recruit an RNA-side specialist on the Discord before 1 Dec. **Do that** — the published task
  is RNA-centric and neither of you is an RNA person.