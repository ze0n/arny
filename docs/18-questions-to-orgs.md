# 18 — Questions to the organizers

Source: `sources/A51_Hackathon-Problem_Statement.pdf`, `sources/A51_Hackathon-Judging_Criteria.pdf`,
`sources/data_set/README.md`, plus the data checks in this file's appendix.

Every question below is here because **the answer changes what we build**. Each one carries the
decision it unblocks and the **default** we proceed with if nobody answers. Do not block on any of
them: ask, write the default into the README, move.

Order of operations: **Tier 1 at the welcome coffee / right after the intro** (they gate the whole
day). **Tier 2 at the workshop or the first mentor pass.** **Tier 3 on Discord, async.**

---

## Tier 1 — ask before we commit to a track (10:00–12:00, Dec 1)

**Q1. TuringDB: what exactly is running on site?**
Is there a live instance with this dataset already loaded as a graph (nucleotide nodes, backbone +
base-pair edges), or do we build the graph ourselves from `interactions.csv`? Endpoint, auth, query
language, who is the on-site contact, and are there worked examples beyond the GitHub repo?
→ *Decides:* whether the graph track is a 2-hour integration or a 10-hour build.
→ *Default if unclear:* build graphs locally (ViennaRNA → edge list → PyG), treat TuringDB as a
presentation layer only, do not put it on the critical path.

**Q2. Compute: what does each team actually get?**
GPU type and count, hours, who provisions it, and — the one that bites — **is outbound bandwidth
good enough to pull model weights from HuggingFace/Zenodo on site** (RiNALMo-650M, Boltz-2 are tens
of GB), or is there a local mirror / pre-baked AMI?
→ *Decides:* which pretrained models are reachable at all.
→ *Default:* we arrive with Tier 1+2 weights pre-downloaded; assume no usable egress.

**Q3. Claude credits: which models, what limits?**
Per-team key or shared? Rate limits and token budget? Any restriction on agentic / long-running use?
→ *Decides:* whether the orchestration play (`prompts/protocol.md`) is viable or decorative.
→ *Default:* use our own key, keep the agent loop small.

**Q4. Licence clearance: what counts as "cleared"?**
The criteria say published weights are not open weights, and "if you want to use one, ask the
authors, and tell us." Concretely: is a sent email enough, or do we need a written grant in hand
before we may use the weights? And which of the seven listed models do the organizers already
consider usable — RNA-BAnG and RibonanzaNet in particular (a repo with no licence file, and Kaggle
terms, respectively)?
→ *Decides:* whether RiNALMo / RNA-BAnG / RibonanzaNet can appear in the final pipeline or only in
an ablation we report as unusable.
→ *Default:* build the headline result on permissively-licensed components only (RNA-FM, ESM-2,
ViennaRNA, Boltz-2 MIT); anything unclear goes into an appendix ablation with the licence noted.

**Q5. Is the d2 (two-base spacer) context off-limits, or just not shipped?**
The dataset README drops it as "a separate assay". It is public in the Katz release, and the ground
rules allow any publicly available data. May we pull it back in as a **second assay** for the
cross-assay side quest — same library, different context, r = 0.08, a far cleaner bridging testbed
than Buenrostro — or do the organizers consider that out of bounds?
→ *Decides:* whether our bridging experiment uses d2 (cheap, same library, 9.8k sites) or only
Buenrostro 2014 (large, in vitro, r = 0.17 ceiling).
→ *Partly answered (1 Dec):* public external data is confirmed allowed (see Q6). d2 is public, so
it is covered by the letter of that answer — but it was dropped deliberately, so get a one-line
confirm before it appears on a slide.
→ *Default:* use it, clearly labelled as an external public dataset, and report both bridges.

**Q6. Which generalisation axis do the judges weigh most?** — **ASKED, ANSWERED (1 Dec).**
> Organizers: they do not think going outside the three proteins is achievable here; the RNA side is
> where the chance is. Bringing in **more public data** is confirmed allowed.

→ *Decision:* the headline is the **RNA axis**, not leave-one-protein-out. Build the RNA split
ladder in `docs/03-strategy.md` §1.2 and put the hardest rung on slide 1. LOPO becomes a time-boxed
(≤ 90 min) **declared negative**: pre-register it, run train-on-{MS2,PP7} → Qβ, report it against
the attenuation ceiling, and say why three proteins cannot support the claim. A well-supported
negative counts fully, and an organizer-predicted negative costs us nothing to confirm — but it does
not earn slide 1.
→ *Still open (one line, cheap):* **does "more public data" extend to the d2 spacer context** (see
Q5) — it is public, but they dropped it deliberately, so confirm rather than assume.

---

## Tier 2 — the label and the assay (workshop / first mentor pass)

**Q7. Can we have the pre-collapse dose–response summary?**
`rscore` is a log-likelihood ratio built from the regression slope, R² and sd over the top three
induction bins, scored against positive/negative control Gaussians. Can the organizers release
**the three summary statistics, the per-variant read or cell counts, and the control Gaussian
parameters**? Any one of them turns an unweighted regression into a confidence-weighted one, and the
counts tell us which of the 3,381 rows below −20 are biology and which are thin sampling.
→ *Decides:* whether we can fit a heteroscedastic / measurement-error model — the highest-leverage
"information from outside" that costs no GPU time.
→ *Default:* winsorize at [−20, 50] as the README's own ρ computation does, and model the noise as
a function of design class and rscore magnitude.

**Q8. Is the very negative tail real?**
Min −249, 1st percentile −113. The README says a negative value means the reporter went *up* with
induction. Genuine phenotype (burden, titration, antitermination) or sampling artifact? What
transform do the organizers consider fair?
→ *Decides:* loss and metric — raw Pearson is dominated by this tail.
→ *Default:* Spearman plus binder AUPRC at the 3.5 threshold as primary, raw Pearson reported but
not headlined, clipping stated explicitly.

**Q9. Is the missingness informative?**
742 aptamers are measured against one protein only and 3,106 against two, and those subsets skew
hard negative: mean rscore −17.9 / −10.9 / −7.1 for 1 / 2 / 3 proteins measured. Was a pair dropped
for read depth, for library construction, or by design? **May we treat a missing (aptamer, protein)
pair as weak evidence of non-binding?**
→ *Decides:* whether missingness is a free source of ~7k negative-ish examples, and whether
unseen-protein evaluation on those rows is biased.
→ *Default:* keep missingness out of training; report the skew as a caveat on every orthogonality
claim (absence ≠ measured non-binding).

**Q10. `structure` and `mfe` provenance.**
Which folding tool, version and parameters produced them, and was the aptamer folded **alone** or in
the construct context (`prefix` C + aptamer + `suffix` + the mCherry 5′ region)? 388 distinct
structures for 9,850 sequences points at constrained or aptamer-only folding.
→ *Decides:* whether we refold in context with ViennaRNA 2.x — which we think is the right
biophysics, since the ribosome sees the whole 5′ leader — or stay comparable with the supplied
column.
→ *Default:* keep both, supplied column as baseline feature and in-context refold as ours, and
report what the difference buys.

**Q11. What is `suffix`, biologically?**
It looks like **frame padding**: `1 + site_length + len(suffix)` is a multiple of 3 on 25,062 of
25,063 rows. Confirm it is a spacer keeping mCherry in frame and is not part of the structural site.
And: `apt_aaab661d0c` / PP7 / length 19 / empty suffix (`ms2_LitGreenleaf`) is the one row that
breaks the rule — annotation bug or real?
→ *Decides:* whether the suffix enters the fold, and whether that row is dropped.
→ *Default:* fold aptamer + suffix, keep the odd row flagged, show it changes nothing.

**Q12. Which key is authoritative for splitting?**
48 `aptamer_id` values carry more than one `variant_id`, and 9,851 ids cover 9,850 distinct
sequences. Split grouped by `aptamer_id`, by sequence, or by sequence cluster at a stated identity
threshold? Is there a clustering the organizers consider standard (CD-HIT-EST, edit distance ≤ k) so
that teams' numbers are comparable at all?
→ *Decides:* comparability of our numbers with everyone else's.
→ *Default:* group by sequence, then single-linkage edit-distance clusters at ≤ 3, and publish the
split files in the repo.

**Q13. Is there any wet-lab follow-up?**
For the design track — if we hand over a ranked list of orthogonal, non-repetitive sites, is there
any chance A51 or the Katz lab tests them? If so, in what format and how many sequences?
→ *Decides:* whether the design deliverable is a slide or an actual ordered oligo list with
specificity margins and a falsification criterion.
→ *Default:* ship 24 sequences with predicted margins, uncertainty and an explicit falsification
statement, as the problem statement asks.

---

## Tier 3 — rules, submission and errata (async, Discord)

**Q14. Does "publicly available" constrain the *model* as well as the data?**
Pretrained weights are often trained on corpora we cannot inspect, and a paid structure-prediction
API is reproducible only by whoever pays for it. Are both acceptable if documented?

**Q15. Submission mechanics.** Public or private repo? Exact code-freeze time versus slide deadline?
Pitch length and format — slides only, or may we run a notebook or the VR demo live? Does the README
or the pitch carry more weight with the jury?

**Q16. Benchmark comparability.** The statement asks "what is a good benchmark in this case?" — do
the organizers want teams to converge on one shared definition so results compare, and would they
adopt one proposed mid-event? We would offer split files plus metric code as an artifact in its own
right.

**Q17. Baselines.** Is there a reference implementation of the Katz et al. ~0.5 result, or do we
reproduce it ourselves? Under *our* splits that number will drop — is that understood as expected
rather than as us weakening the baseline?

**Q18. Buenrostro 2014.** Is a preprocessed copy available on site? And what sequence mapping
between it and this library produces the quoted r = 0.17 — we want to clear a number that is
actually comparable, not a differently-defined overlap.

**Q19. Anything else changed from the published release?** The README lists four edits (`ddg`
removed, one spacer context kept, 74 malformed rows dropped, MS2 wild type corrected). If we
re-derive features from the original Katz release and values differ, is that our bug or an
undocumented edit?

**Q20. Pre-registration.** Negative results "count fully". Would the jury value a **frozen
hypothesis registry** — hypothesis and split declared in a git commit before the test set is touched
— or do they simply want a clean narrative at 17:00? (`hypotheses/` is already wired for this.)

---

## Appendix — checks behind the questions

Run on `sources/data_set/interactions.csv` (25,063 rows, 16 columns):

| check | result | feeds |
|---|---|---|
| NaNs | `suffix` 8,188 (empty string), `replicate_group` 24,908; nothing else | Q11 |
| `len(structure) == site_length` | 100% — structures are aptamer-only, no context | Q10 |
| distinct structures | 388 for 9,850 sequences | Q10 |
| `mfe == 0` | 117 rows | Q10 |
| rscore | min −249.02, 1% −113.19, median −0.86, 99% 12.02, max 42.74; 3,381 rows < −20; 3,074 rows > 3.5 | Q7, Q8 |
| proteins per aptamer | 3 → 6,003 · 2 → 3,106 · 1 → 742 | Q9 |
| mean rscore by that count | 3 → −7.14 · 2 → −10.93 · 1 → −17.91 (missingness is **not** at random) | Q9 |
| singletons by protein | PP7 286, Qβ 242, MS2 214 (no single protein explains the dropout) | Q9 |
| frame: `1 + site_length + len(suffix)` | multiple of 3 on 25,062 / 25,063 rows; totals 15/18/21/24/27/30 | Q11 |
| the exception | `apt_aaab661d0c`, PP7, len 19, empty suffix, `ms2_LitGreenleaf` → total 20 | Q11 |
| replicate groups | 55 groups: 46 × 2 rows, 4 × 6, 4 × 8, 1 × 7 | Q7 |
| sequence vs id | exactly 1 sequence carries more than one `aptamer_id` | Q12 |
