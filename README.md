# arny — InterfaceHack (A51 AI × Bio Hackathon) prep

**Event:** InterfaceHack, A51, 1–2 December 2026, Agoranov, Paris. Part of BioWeek.
Supported by Claude and AWS Startups.
**Task:** learn patterns of **RNA–protein binding**. Problem statement and judging criteria are
revealed on the day.
**Team:** you (AI/SWE/DS) + a protein engineer. Teams are 2–5 — there is room for an RNA specialist.

## Read in this order

| Doc | What it's for |
|---|---|
| [`docs/18-questions-to-orgs.md`](docs/18-questions-to-orgs.md) | **Questions to ask the organizers on the day**, tiered, each with the decision it unblocks and our default if unanswered. |
| [`docs/02-event-facts.md`](docs/02-event-facts.md) | Only what the organizers have actually said, incl. the confirmed dataset. **Start here.** |
| [`docs/03-strategy.md`](docs/03-strategy.md) | The task, the model ladder, the design deliverable. The one doc to read twice. |
| [`docs/08-a51-and-jury.md`](docs/08-a51-and-jury.md) | A51's motivation + **all five judges and what each rewards.** Highest value per word. |
| [`docs/04-resources.md`](docs/04-resources.md) | Datasets, models, tools — verified download status, what to pre-download. |
| [`docs/05-llm-playbook.md`](docs/05-llm-playbook.md) | How Anthropic and OpenAI beat specialist ML, and how to transfer it to RNA. |
| [`docs/06-execution.md`](docs/06-execution.md) | Hour-by-hour plan sized to the real ~20 productive hours. |
| [`docs/07-compute.md`](docs/07-compute.md) | What "AWS credits" means, instance choices, fallbacks, pre-event checklist. |
| [`docs/09-structure-tools.md`](docs/09-structure-tools.md) | RoseTTAFold2NA / RF3 / Boltz / paid APIs — licences, and why mostly *don't*. |
| [`docs/11-resources-page-verbatim.md`](docs/11-resources-page-verbatim.md) | Verbatim capture of A51's resources page (blurred in-browser, present in the HTML). |
| [`docs/10-summary-ru.md`](docs/10-summary-ru.md) | **Полный разбор по-русски** с объяснением биологии и списком чтения. |
| [`docs/12-for-biologist-ru.md`](docs/12-for-biologist-ru.md) | **Брифинг для биолога (рус.)** — задача простым языком + 8 ролей в команде. Можно отправлять как есть. |
| [`docs/01-brief.md`](docs/01-brief.md) | The original handoff brief. Superseded in parts — see its revision note. |
| [`docs/99-links-raw.md`](docs/99-links-raw.md) | Raw link dump, kept for provenance. |

## The five things that matter most

1. **The task is confirmed: aptamer × protein pairs → brightness of an autorepressor circuit.**
   Brightness is **inverse** to binding (tight pair → dim cell) and it is a *functional circuit
   readout, not an affinity* — saturating at both ends, confounded by aptamer folding and protein
   expression. Both sides vary, so it's a two-tower interaction model. → `docs/03-strategy.md` §1

2. **"No splits are provided — choosing them is part of the problem", and "generalization" is a
   judging criterion.** Build three axes — unseen pair / unseen aptamer / **unseen protein** — and make
   the gap between them your headline. On synthetic data the leakage gap is **+0.37 Spearman**; the rig
   is in `scripts/`. → `docs/03-strategy.md` §1.2

3. **One judge wrote the canonical papers on ML for aptamer selection.** Andrea Di Gioacchino
   co-authored the RBM-on-SELEX-aptamers paper (PLOS Comp Bio) and RBM RNA-switch design (Nature
   Comms 2025). He will read your validation protocol first, and interpretable/generative models are
   his language. Read both papers. → `docs/08-a51-and-jury.md`

4. **ProRB has no public weights** — the Zenodo release is a 55.9 kB zip of code. Drop it from the
   critical path; keep the cross-attention idea. Usable stack: RNA-FM + ESM-2 + ViennaRNA.
   → `docs/04-resources.md` §0

5. **Anthropic's result came from orchestration, not a better model** — a 16,000-word protocol prompt,
   two-thirds of it about pacing, delegation and verification; tools built from source at runtime; a
   z-score ensemble of co-folding predictors as the filter. That filter **degraded badly on their one
   RNA target**. Copy the architecture, replace the filter with a model trained on A51's assay.
   → `docs/05-llm-playbook.md`

## Layout

```
docs/        numbered docs, read in order
prompts/     protocol prompt for agent-driven campaigns (draft before Dec 1)
scripts/     predownload, smoke test, synthetic-library dry run
notebooks/   exploration
data/        gitignored — raw/, cache/, models/
src/         pipeline code written on the day
```

## Before Dec 1

**30 November: the dataset, problem-statement PDF, starter code and AWS onboarding all go live.**
Get them that day, not on the 1st.

See the checklist at the end of [`docs/07-compute.md`](docs/07-compute.md). The three highest-value
items: run the **synthetic-library dry run** end to end, **pre-download Tier 1 + 2** weights and data,
and **draft `prompts/protocol.md`**.
