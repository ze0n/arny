# Hypothesis triage against the real dataset — 2026-12-01

The 23 hypotheses were written before the problem statement existed, against a synthetic
generator whose label (`brightness`) was assumed **inverse** to binding. The real label
(`rscore`) is **positive** with repression. `sources/data_set/README.md` is now the authority.

Measured baseline, all axes, `config_hash 1b7a1e875b`, GBDT, 426 features:

| axis | spearman | sd | gap vs random |
|---|---|---|---|
| random | 0.4356 | 0.0019 | — |
| unseen_aptamer | 0.4075 | 0.0037 | 0.028 |
| unseen_protein → PP7 | 0.3855 | 0.0023 | 0.050 |
| unseen_protein → Qb | 0.3640 | 0.0013 | 0.072 |
| unseen_both → PP7 | 0.3547 | 0.0328 | 0.081 |
| unseen_protein → MS2 | 0.3269 | 0.0009 | 0.109 |
| unseen_wt_shell (≥8 mut) | 0.3207 | 0.0033 | 0.115 |
| unseen_design | 0.2685 | 0.0259 | 0.167 |

Noise ceiling ρ = 0.787, 95% CI [0.455, 0.865], n = 55 groups. Negative control +0.0151.

## Dead — the real data has no such column

| id | why |
|---|---|
| **H09** plate artifact | no plate/well. FACS bins, not plates. Nearest covariate is `suffix`. |
| **H13** drop censored | no `censored`. Superseded by `data.y_clip` and the −249 tail. |
| **H20** protein electrostatics | 3 proteins. Memorisable, not generalisable. |
| **H22** boltz co-folding | already rejected; structure ships with the data anyway. |

## Alive but changed meaning

| id | what changed |
|---|---|
| **H03** protein-side-only | now a **control**, not a hypothesis: with 3 proteins it measures how much score is "which protein", a floor to subtract. |
| **H05** RNA structure | the file **ships** `structure` and `mfe`, and Katz already used predicted structure to reach ~0.5. So this is baseline, not contribution. Reframe as *recomputed ViennaRNA ensemble features vs the shipped MFE fold*. |
| **H07** longer k-mers | sequences are 14–27 nt. A 20-mer has 15 6-mers across 4096 columns. Expect this to fail; that is a result. |
| **H08** protein k-mers | 3 proteins. Dead in effect. |
| **H10** RNA-FM | **the main event.** Weights already in `data/models`. Check the licence — the judging criteria make it a graded ground rule. |
| **H11** ESM-2 | 3 proteins. Confirmed worthless: dropping the protein one-hot changes →MS2 transfer by 0.0009. |
| **H12** latent affinity | the saturating link must be re-derived: `rscore` is unbounded below and *positive* with binding. |
| **H14** cluster strictness | matters more than expected: at cosine 0.9 the 9850 sequences give 7785 clusters, so `unseen_aptamer` ≈ `unseen_aptamer_id`. `unseen_design` is the stricter axis. |

## New — only possible now

| id | idea |
|---|---|
| **H24** hairpin anatomy | `arny/anatomy.py`. Parses the shipped dot-bracket into lower stem / bulge / upper stem / loop and scores each against the published per-protein consensus. The parser recovers the three wild types exactly (MS2 upper stem 2 bp + loop 4 nt; PP7 4 bp + 6 nt). **In the base config already.** |
| **H25** y_clip sensitivity | does the −249 tail carry signal or noise? Sweep `data.y_clip`. |
| **H26** per-protein heads | one model per protein vs one shared. The README says the three read the hairpin by different rules. |
| **H27** cross-assay bridge | Buenrostro 2014, in-vitro MS2 affinity, 129,248 sequences. Published agreement with this screen is r = 0.17. Beat that and it is a real result. |
| **H28** binder classification | 12.2% of rows clear 3.5, and 26 of 239 repeat pairs disagree on that call. Ranking may be the wrong frame; calibrated classification with an explicit unresolved band may be the honest one. |
| **H29** orthogonality design | propose sites binding one protein and not the other two. The README says QCP binds the MS2 site and MCP binds the Qβ site, so orthogonality is a design target, not a given. This is the "design, not only prediction" criterion. |
