> **⚠️ SUPERSEDED 2026-12-01.** Written before the problem statement was released, from the
> teaser page. The label is `rscore` and is **positive** with binding, not `brightness` inverse to
> it. The authority is `sources/data_set/README.md`. Read this doc for strategy, not for facts.

# 11 — Verbatim capture: A51 hackathon resources page

**Source:** `https://a51tx.com/hackathon/resources/`
**Captured:** 2026-11-28
**Method:** plain HTTP GET, HTML tags stripped. No login, no API, no circumvention — the text is
server-rendered into the public HTML.

**Why this file exists:** in a browser the cards are **CSS-blurred** behind a "Coming on 30 NOVEMBER"
overlay, so a human sees frosted glass. The text is nevertheless present in the DOM, which is why a
text fetch reads it cleanly. (Confirm yourself: `Ctrl+A`/`Ctrl+C` on the page, or `Ctrl+U` for source,
or `F12` → Console → `document.querySelectorAll('*').forEach(e=>e.style.filter='none')`.)

> ⚠️ **Two cautions.**
> 1. **This is pre-release.** A51 intends it to be unread until 30 November, and the wording may still
>    change. Treat it as a strong signal about the *shape* of the task, not as the final spec. The
>    actual dataset, the problem-statement PDF, the starter repo and AWS onboarding are still behind
>    `#` links and genuinely do not exist yet.
> 2. **Don't advertise it.** Using it for your own prep is fine. Posting "the dataset description is
>    readable in the page source" into the participant Discord throws away the head start and reads
>    badly to the people judging you.

---

## Verbatim text

```text
A51 Hackathon
Participant resources

Everything you need to start building.
Dataset, problem statement, baselines, compute and logistics — in one place.

← Back to hackathon

Start here

The dataset                                                      [Link coming soon]

  RNA aptamer sequences paired with protein sequences, plus the measured brightness
  of an autorepressor circuit built from each pair. Brightness is the readout of
  interaction strength: a tight pair represses the circuit and the cell goes dim, a
  weak pair leaves it bright.

  How to use it: predict the brightness readout for pairs the dataset does not
  contain. No splits are provided — choosing them is part of the problem.

  [Download dataset]

Problem statement                                                             [PDF]

  The full challenge brief: the goal, context, what is measured, how to approach it,
  and how submissions are judged.

  Read first: the judging criteria — originality, generalization, scientific rigor,
  and insight.

  [Open problem statement]

Technical appendix                                               [Link coming soon]

  Models, datasets and baselines worth knowing about — protein and RNA foundation
  models, public protein–RNA datasets, and physics-based scoring tools.

  Note: nothing in the appendix is required, and nothing in it is a hint.

  [Open appendix]

Starter code & baselines                                         [Link coming soon]

  A starter repository with data loaders, an example split, and a simple baseline you
  can run end-to-end, so you spend day one on ideas rather than plumbing.

  How to use it: clone, run the baseline, then replace the model with your own
  approach.

  [View repository]

Compute (AWS)                                                    [Link coming soon]

  Cloud compute provided for the event through AWS. Access details, credits, and
  setup instructions for GPU instances.

  How to use it: follow the onboarding guide to spin up an environment with the
  foundation models pre-installed.

  [Get access]

Community & support                                              [Link coming soon]

  The chat channel for participants: ask organizers questions, find teammates, and get
  help during the two days.

  How to use it: join before you arrive and introduce yourself in the welcome channel.

  [Join the channel]

Schedule & venue                                                 [Link coming soon]

  The two-day run of show and how to find us: Agoranov, Paris — 1–2 December 2026, as
  part of Paris BioWeek.

  How to use it: check in at the listed arrival time; detailed agenda and directions to
  follow.

  [See schedule & map]

Coming on 30 NOVEMBER

Everything here goes live on 30 November. In the meantime, get in touch if you have a
question.
```

---

## What's new here, beyond what we already had

Three details worth acting on:

1. **"an environment with the foundation models pre-installed"** — the AWS instances come
   pre-provisioned with foundation models. This materially de-risks `07-compute.md`: you may not have
   to download RNA-FM/ESM yourself on the day. **Still pre-download at home** (you don't know which
   models, and you want a local fallback), but the panic scenario is less likely. It also hints the
   organizers expect foundation-model approaches, so they won't be a differentiator — everyone will
   have them.

2. **The starter repo ships "an example split"** — note *example*, not *the* split. Combined with "No
   splits are provided — choosing them is part of the problem", the example split is almost certainly
   a naive one, included as plumbing rather than as a recommendation. **Do not inherit it silently.**
   Beating the example split's optimism with your own leakage-controlled design is a ready-made
   narrative, and it's exactly what `scripts/splits.py` demonstrates.

3. **"nothing in the appendix is required, and nothing in it is a hint"** — stated twice over. The
   appendix lists "protein and RNA foundation models, public protein–RNA datasets, and physics-based
   scoring tools", which tracks `04-resources.md` closely. Treat it as confirmation that our resource
   inventory is pointed the right way, not as a shopping list.

Still unknown and only resolvable on 30 Nov / 1 Dec: number of pairs, sequence lengths and ranges,
replicate structure, brightness units and dynamic range, the official metric, and whether there is a
design round.