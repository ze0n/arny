# arny — InterfaceHack (A51 AI × Bio Hackathon) prep

**Event:** InterfaceHack, A51, 1–2 December 2026, Agoranov, Paris. Part of BioWeek.
Supported by Claude and AWS Startups.
**Task (confirmed 2026-12-01, from `sources/`):** predict **`rscore`** for RNA hairpin x coat
protein pairs. `rscore` is a dose-response summary from a live *E. coli* reporter screen
(Katz et al., *Nat Commun* 12:1576, 2021, CC BY 4.0). **High `rscore` = strong repression =
strong binding.** 25,063 pairs, 9,850 hairpins of 14-27 nt, **three** proteins (PP7, MS2, Qb).
**Team:** you (AI/SWE/DS) + a protein engineer.

> ⚠️ **Everything in `docs/` predates the real problem statement** and was written from the
> teaser page. It says the label is *brightness*, **inverse** to binding. That is wrong: the
> sign is flipped and the assay is a dose-response series, not a single readout. The authority
> is **`sources/data_set/README.md`**. Where the two disagree, `sources/` wins.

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

1. **The generalisation ladder is the headline.** Same config, same 426 features, GBDT:

   | axis | spearman | gap vs random |
   |---|---|---|
   | random (flattering by construction) | 0.436 | — |
   | unseen aptamer cluster | 0.408 | 0.028 |
   | unseen protein → PP7 / Qb / MS2 | 0.386 / 0.364 / **0.327** | 0.050 / 0.072 / 0.109 |
   | unseen wild-type shell (≥8 mutations) | 0.321 | 0.115 |
   | unseen design class | **0.268** | **0.167** |

   Noise ceiling ρ = 0.787, 95% CI [0.455, 0.865] from only 55 replicate groups. Negative
   control +0.015. Published models reach ~0.5 on a random split.

2. **Three proteins, not a protein population.** "Unseen protein" is leave-one-out over three
   named transfers with no error bar across proteins. Any protein-side featurisation is a
   3-level categorical: removing the protein one-hot entirely moves the →MS2 transfer by
   **0.0009**. The surprise is that **MS2 is the hardest target, not PP7**, which runs against
   the homology argument (MS2 and Qb are homologous; PP7 is from another phage).

3. **Secondary structure is not "outside information".** The dataset ships `structure` and
   `mfe` per row, and Katz reached ~0.5 using nothing external *except* predicted structure.
   So folding features are the baseline. The contribution has to come from elsewhere.

4. **`design_class` is the strongest leak in the file.** 48 classes of near-identical variants.
   A random split spreads a class across train and test; holding classes out costs 0.167
   Spearman. That gap *is* the result.

5. **The label is unbounded below and 13.5% of rows are clipped.** `rscore` runs −249 to +43,
   median −0.86. A very negative value means the reporter went *up* with induction — a
   different event, not "weak binding". `data.y_clip = [-20, 50]` follows the dataset README,
   which uses the same clip before quoting its replicate agreement.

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
