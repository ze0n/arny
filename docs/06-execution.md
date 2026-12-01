> **⚠️ SUPERSEDED 2026-12-01.** Written before the problem statement was released, from the
> teaser page. The label is `rscore` and is **positive** with binding, not `brightness` inverse to
> it. The authority is `sources/data_set/README.md`. Read this doc for strategy, not for facts.

# 06 — Execution plan sized to the real clock

## The real budget

Hacking starts **12:00 Tue 1 Dec** and presentations are **17:00 Wed 2 Dec**. That is **29 hours wall
clock**, of which realistically **18–20 are productive** after dinner, sleep and the presentation prep.
Plan for 20, and freeze at T+24.

Allocation: **60% model + evaluation · 20% the design/search deliverable · 20% presentation and
reproducibility.** The last 20% is not padding; a correct result nobody understands loses to a decent
result clearly explained.

## Timeline

| Clock | T+ | Work | Owner |
|---|---|---|---|
| Mon 11:00 | — | Intro + workshop. **Listen for: the official metric, the split protocol, whether there's a design round, what the assay is.** Write it down verbatim. | both |
| Mon 12:00 | 0 | Lunch-and-read. Load the data. Answer: is the protein fixed? how many unique RNAs? label distribution? length distribution? duplicates? → pick Shape A or Shape B (`03-strategy.md` §1). **Do not write a model yet.** | both |
| Mon 13:00 | 1 | **M0 running end-to-end**, submitted if there's a leaderboard. k-mers + CatBoost. A submitted mediocre score at T+1 removes all downstream panic. In parallel: build the leakage-controlled splits. | you |
| Mon 14:00 | 2 | Biologist interrogates mentors: what do the negatives mean? detection limit? replicates? batches? known motif for this protein? Any published structure? | teammate |
| Mon 15:00 | 3 | **M1** (one-hot CNN) + **M2** (ViennaRNA features). First honest ablation table: random split vs held-out split, with and without structure features. | you |
| Mon 17:00 | 5 | **M3**: cache RNA-LM embeddings for every unique RNA → CatBoost/MLP. Compare on identical splits. | you |
| Mon 18:00 | 6 | Dinner. **Decision point:** pick exactly ONE stretch — (a) M4 fine-tune, (b) M5 epistasis head, (c) the design panel. Not two. Write the decision down. | both |
| Mon 20:00 | 8 | Execute the stretch. Meanwhile: error analysis — which sequences does the model miss, and is there a biological pattern? That pattern is your slide. | both |
| Mon 23:00 | 11 | **M6 ensemble** + checkpoint everything. Submit. Sleep. | you |
| Tue 09:00 | 21* | Re-verify the overnight run on held-out data. Freeze the model. No new architectures after this point. | you |
| Tue 10:00 | 22* | Build the **design panel**: 96 sequences with score, uncertainty, distance-to-training, trust-region flag. Biologist sanity-checks and vetoes. | both |
| Tue 12:00 | 24* | Lunch. **Code freeze.** README + repro script + final numbers table. | you |
| Tue 13:00 | 25* | Slides. Optional: one Boltz-2 complex for the best designed sequence → take it to Marc Baaden for VR. | both |
| Tue 15:00 | 27* | **Rehearse twice, out loud, timed.** Cut 30% of the slides. | both |
| Tue 17:00 | 29* | Present. | teammate leads the biology, you lead the method |

\* elapsed hours including the overnight gap.

## Hard rules

1. **Have something submittable by T+1 and keep it submittable.** Never be in a state where nothing works.
2. **One stretch, chosen once, at T+6.** The classic hackathon loss is two half-finished ambitions.
3. **Every number on a slide comes from the leakage-controlled split**, with the official-metric number
   alongside. If they differ, say so — that difference may be your most interesting finding.
4. **Nothing new after T+21.** Day 2 is for consolidation, the design panel, and the story.
5. **Git commit every hour.** Cheap insurance, and it's your reproducibility evidence.
6. **The biologist is not a mascot.** Their jobs: decode the assay, call out false negatives and batch
   effects, veto biologically absurd designs, specify the plate, and present the biology. If they're
   idle you are wasting half your team.

## What a winning presentation looks like (6 slides)

1. **The problem in their words** — 4^80 is 10 Earth masses; you cannot enumerate, so you must learn
   and search.
2. **The data, honestly** — what the labels are, how many, and the leakage trap you found in the
   obvious split.
3. **The ladder** — one table: model × split × metric. Shows rigour, costs one slide.
4. **The finding** — one sentence. "RNA secondary-structure accessibility adds X on held-out
   clusters" or "the landscape is non-additive: pairwise terms add Y". One claim, properly supported.
5. **The deliverable** — the 96-well plate, with uncertainty and trust-region columns visible. "Here
   is what we would test on Monday, and here is what we are not confident about."
6. **What we did not validate** — explicit. This slide wins trust with scientist judges and costs
   nothing.

Plus the VR demo if it happens, and a one-command repro script in the repo.

## Risk register

| Risk | Mitigation |
|---|---|
| Shared compute arrives late / is contended | M0–M2 are CPU-only. Have them working before you need a GPU. |
| Dataset is tiny (<2k labels) | Then deep models lose. Lean on M0 + M2 + strong regularisation + cross-validation, and pivot effort to the design panel. |
| Dataset is Shape B after all | The data layer hedges it (`03-strategy.md` §1). Switch the protein encoder on. |
| No leaderboard, judged on story | Then the design panel and the honesty slide matter more than the metric. Budget shifts to 40/40/20. |
| Venue wifi dies | Everything in Tier 1–2 of `04-resources.md` is already on disk. |
| You spend 6 hours making ProRB work | **It has no weights.** 30-minute check, then drop it. |