# C2 E2 — Original 51-event / 14-episode historical ERA5 A/B/C analysis

**Status: historical descriptive sensitivity, not approved climate attribution or operational forecast validation.**

## Archived reproducible evidence

- Original 2024 EIA source-locked 51 event BA-days / 14 episodes: [run 46317755553](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46317755553).
- Source-qualified 2023 controls: [run 46317829349](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46317829349).
- 408/408 original UTC dates, 59 ARCO ERA5 batch archives, A/B/C original SHA and hour checks: [run 46560989145](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46560989145).
- Full sample 51-event-day / 1040-control-day A/B/C matching: [run 46562467526](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46562467526).
- Matched-pair EIA D/DF APE contrasts, common-event / different-control audit: [run 46567644472](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46567644472).
- Conditional episode-cluster bootstrap, 3000 draws: [run 46569462291](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46569462291).

## Event sample and matching conditions

CISO 17 event BA-days / 5 episodes; AZPS 16 / 5; BPAT 18 / 4. Original eligible historical 2023 controls: CISO 353, AZPS 340, BPAT 347. Same weekday, within 10% observed peak load and one-to-one historical control usage. Same-month or adjacent-month windows and 2, 4 or 6 °C daily mean ERA5 temperature tolerance. Candidate geographic sources A/B/C are unapproved proxy masks.

### Matched event BA-days out of 51

| Matching month window | Temperature caliper | A | B | C |
|---|---:|---:|---:|---:|
| Same month | 2 °C | 19 | 18 | 20 |
| Same month | 4 °C | 21 | 22 | 22 |
| Same month | 6 °C | 23 | 23 | 22 |
| Adjacent month | 2 °C | 30 | 32 | 33 |
| Adjacent month | 4 °C | 35 | 35 | 36 |
| Adjacent month | 6 °C | 36 | 36 | 36 |

Month-window relaxation changes match coverage markedly. Differences in matched counts are not themselves forecasting-performance differences or causal temperature effects. Identical totals can still hide different selected controls.

## Exploratory matched DF APE contrasts (adjacent-month, ±2°C)

**Definition:** original 2024 event's archived EIA D/DF absolute percentage error minus selected original 2023 control's archived EIA D/DF absolute percentage error, in percentage points (pp). Positive means the retrospective event-day source-recorded APE exceeds that of the selected historical control. Historical original first-issued DF vintage is unverified.

| BA | Proxy | Matched BA-days | Day-weighted APE contrast, pp | Equal-episode mean contrast, pp | Conditional episode-bootstrap 95% interval, pp |
|---|---|---:|---:|---:|---|
| CISO | A | 5 | +1.918 | +0.927 | [-3.470, 4.960] |
| CISO | B | 6 | +0.995 | +1.148 | [-2.794, 5.267] |
| CISO | C | 6 | +0.706 | -0.329 | [-2.930, 2.926] |
| AZPS | A | 16 | -0.102 | -0.032 | [-0.778, 0.738] |
| AZPS | B | 16 | -0.102 | -0.032 | [-0.778, 0.738] |
| AZPS | C | 16 | -0.102 | -0.032 | [-0.778, 0.714] |
| BPAT | A | 9 | +0.060 | -0.095 | [-1.761, 1.152] |
| BPAT | B | 10 | -0.309 | -0.537 | [-2.012, 0.436] |
| BPAT | C | 11 | +0.553 | +0.532 | [-0.026, 1.178] |

**Interpretation:** No interval in this primary descriptive scenario excludes zero. The episode-weighted mean sometimes reverses the day-weighted mean (e.g. CISO C, BPAT A). The relatively large interval widths reflect the small effective episode sample. Neither a zero-crossing interval nor its sign establishes causal absence/presence of a climate effect.

### Important selection diagnostics

Within the events matched by **all three** proxies for adjacent-month ±2 °C, the exact controls differ in **CISO 1/3** common events, **AZPS 0/16**, and **BPAT 4/8**. Compare common-event selected-control contrasts separately from full proxy-specific matched samples, since their changing denominators can confound naive comparisons.

### Bootstrap methods and restrictions

Original 2024 *episode* identifiers (five CISO, five AZPS, four BPAT) are the resampling clusters, not individual BA-days. Exactly 3000 draws are requested per BA × month-window × caliper × proxy scenario. On each draw, resample original event IDs with replacement and average episode-specific selected-pair mean APE differences among nonempty sampled episodes. The point estimator averages equally among originally matched episodes. Draws containing no matched episode are discarded and counted. When fewer than three original episodes have any matched day, intervals are withheld. This is a **fixed-selection conditional** episode bootstrap: it does not re-run the assignment inside resampling and omits control-selection and forecast issuance-vintage uncertainty. The interval is **exploratory**, not calibrated inferential coverage in this tiny-cluster setting.

## Manuscript positioning

**Main text:** original 51 BA-day / 14-episode cohort design, 408-day original ERA5 source provenance and A/B/C sensitivity, matchability differences and constraints, and primary adjacent-month ±2°C episode-aware contrasts with explicit limitations.

**Supplement:** all 54 BA × window × caliper × proxy matching variants; full event/control changes; complete episode-bootstrap table; source SHA identifiers, selection gate failures, alternative tolerances. Avoid choosing a favorable proxy or window based on the APE contrast's sign.

**Do not claim:** validated BA operating territory or load-weighted exposures; a physically causal climate-change signal; prospective weather-driven electricity forecasting benefit; a day-ahead *first-issued* EIA forecast without verified issue-time vintage; formal statistical significance based on these exploratory intervals.

## Next design gates

1. Re-run pair selection **within each bootstrap replicate** (episode/block resampling) if targeting total selection-related uncertainty; preserve the same original historical controls and prohibit date leakage.
2. Consider controls' reuse across bootstrap replicates and matching competition; evaluate informative lack of matchability, especially CISO/BPAT, as an outcome instead of ignoring unmatched event episodes.
3. Identify true historical BA service polygons / validated location weights and issue-time EIA DF vintages before any operational validation, causal model, or PyPSA stress attribution.


## Matched-versus-unmatched event selection diagnostic (December 2026)

The original 54-scenario matched-vs-unmatched source event check passed in [run 46703095463](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46703095463), archived artifact `15515963226`. It compares the frozen original **2024 event's own** EIA D/DF APE, not matched-pair event-minus-control APE, and therefore measures descriptive selection imbalance only.

### Adjacent-month, ±2°C candidate geographic proxies

| BA | Proxy | Matched / all event BA-days | Matched event original APE (%) | Unmatched event original APE (%) | Difference (pp) |
|---|---|---:|---:|---:|---:|
| CISO | A | 5/17 | 4.3520 | 3.3876 | +0.9644 |
| CISO | B | 6/17 | 3.6577 | 3.6787 | -0.0210 |
| CISO | C | 6/17 | 3.9024 | 3.5452 | +0.3572 |
| AZPS | A | 16/16 | 1.8823 | N/A | N/A |
| AZPS | B | 16/16 | 1.8823 | N/A | N/A |
| AZPS | C | 16/16 | 1.8823 | N/A | N/A |
| BPAT | A | 9/18 | 2.0249 | 2.2734 | -0.2485 |
| BPAT | B | 10/18 | 1.8676 | 2.5012 | -0.6335 |
| BPAT | C | 11/18 | 1.8907 | 2.5554 | -0.6647 |

All figures are source-log reported, not inferential uncertainty estimates. The primary selection diagnostic uses the original **event** APE only. It does not compare an event against its selected historical **control**; those contrasts are in the previous section.

**Implications:** BPAT matched dates have lower original EIA D/DF APE than unmatched dates under each candidate mask; CISO's sign and magnitude depend on the mask. AZPS has no unmatched events in this scenario. Matching may therefore select nonrepresentative subsets, so analysis restricted to matched events should not be generalized to all 51 events. The diagnostic detects imbalance but does **not** correct it. No first-issue-time DF provenance, BA geography or climate causality is established.

**Additional sensitivity needed:** leave-one-original-episode-out matched event/control contrasts, because the effective independent event count is only 4–5 episodes per BA, and reassess match coverage and contrast under alternative same/adjacent month windows.


## Leave-one-original-episode-out (LOO) stability result

The source-locked [real LOO run 46707232392](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46707232392) passed, with archived artifact `15522051811`. Across **54 original BA × month-window × temperature-caliper × A/B/C scenarios**, each of the **4–5 frozen original episodes per BA** was omitted once: **252** correlated LOO comparisons, with **58** sign flips of the selected-event-minus-control mean EIA D/DF APE contrast (**23.0% of leave-one-episode exclusions**).

These are **highly dependent, scenario-overlapping sensitivity comparisons**, not 252 independent experiments, p-values, or a confidence interval. The matching assignments are held fixed (LOO does **not** re-optimize historical controls after excluding an episode), so this isolates sensitivity of the selected-pair contrast to episode composition, not matching-algorithm selection instability. No inference about climate causality, BA geographic validity or original first-issued DF is licensed.

A more informative primary-scenario (adjacent month, ±2 °C) by-region/by-mask flip count is computed separately by `scripts/c2_e2_summarize_episode_loo_robustness.py`, which requires the original 252-row artifact, preserves all frozen episode exclusions, and refuses to publish if the global 58 sign reversals are not reproduced. Its CI result is not yet included here.


### Source-verified leave-one-episode-out robustness breakdown

Source-verified [run 46713085449](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46713085449) reconciles the original 252 fixed-pair LOO checks and 58 sign reversals (success). The **90 CISO** exclusions include **16** sign reversals (17.8%); **90 AZPS** exclusions include **21** (23.3%); **72 BPAT** exclusions include **21** (29.2%). These checks overlap extensively across temperature thresholds and proxies; these percentages are descriptive instability frequencies, **not** independent failure probabilities.

In the predeclared descriptive reference scenario (adjacent month, 2 °C daily-mean temperature caliper), the number of original episode deletions yielding a sign reversal is:

| BA | Original independent episodes | A | B | C |
|---|---:|---:|---:|---:|
| CISO | 5 | 1/5 | 1/5 | 1/5 |
| AZPS | 5 | 2/5 | 2/5 | 2/5 |
| BPAT | 4 | 2/4 | 1/4 | 0/4 |

**Crucial interpretation:** AZPS's 16/16 complete day-level matchability does not remove episode-composition sensitivity; CISO/BPAT combine partial matchability and episode sensitivity. Proxy C's BPAT zero sign flips must not be promoted as model superiority because matching is fixed and sample selection differs. These descriptive checks **cannot** establish predictive accuracy or causal climate effects.

For main-text framing, prioritize coverage and selection instability, not headline APE signs. Full 54-scenario and 252-exclusion diagnostics belong in Supplementary Material. A subsequent author-predeclared, matched-event-control estimand with assignment repeated inside episode resampling is needed before inferential claims.


## Reoptimized original-episode LOO: historical control selection, not only event composition

The [source-locked reoptimized original 252-scenario episode LOO run 46720511767](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46720511767) completed successfully; synthetic contract tests also passed in [run 46720511671](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46720511671). The original 51 event BA-days, 14 episodes, 2023 control pool, source candidate ERA5 A/B/C masks and *all 54 full-cohort original assignment maps* were verified before deletion analyses.

Previously, original-episode LOO deleted each episode without reoptimizing 2023 controls; the 252 overlapping checks yielded 58 selected-pair mean APE sign flips. Reoptimization after deletion reduced flips to 33, with 25 checks having disagreement between fixed- and refitted-LOO signs. The refitted analyses selected new original event days in 55 checks and changed at least one historical control on common events in 71 checks.

| BA | Original LOO checks | Fixed-pair sign flips | Reoptimized-control sign flips | Checks with changed common-event controls | Checks with newly matched events |
|---|---:|---:|---:|---:|---:|
| CISO | 90 | 16 | 3 | 19 | 37 |
| AZPS | 90 | 21 | 9 | 44 | 18 |
| BPAT | 72 | 21 | 21 | 8 | 0 |
| **Total** | **252** | **58** | **33** | **71** | **55** |

The reference adjacent-month/±2°C scenario shows the following original-episode exclusions causing sign reversals:

| BA | Candidate proxy | Fixed-pair sign flips | Reoptimized sign flips | Changed-control event assignments (summed over episode exclusions) |
|---|---|---:|---:|---:|
| CISO | A | 1/5 | 0/5 | 0 |
| CISO | B | 1/5 | 0/5 | 1 |
| CISO | C | 1/5 | 0/5 | 2 |
| AZPS | A | 2/5 | 0/5 | 6 |
| AZPS | B | 2/5 | 0/5 | 8 |
| AZPS | C | 2/5 | 0/5 | 9 |
| BPAT | A | 2/4 | 2/4 | 1 |
| BPAT | B | 1/4 | 1/4 | 1 |
| BPAT | C | 0/4 | 0/4 | 0 |

The changed-control assignment measure in the second table counts changes on overlapping event days **across repeated episode deletions**, not independent unique control dates. The counts of checks with newly matchable events similarly describe overlapping scenarios, not extra independent BA-days.

**Interpretation:** Historical control competition drives appreciable post-deletion instability in CISO and AZPS, whereas BPAT has fewer opportunities to restore originally unmatched event days and retains episode-composition sign sensitivity in these descriptive checks. A reduction from 58 to 33 sign reversals is **not** bias correction or a statistical power gain; it is a direct demonstration of *dependence on how the assignment problem is recomputed*.

**Outstanding barriers:** unapproved BA operating geography, unverified original issue-time D/DF vintage, no independently authenticated external source archive beyond original workflow provenance, no causal climate signal. This LOO refitting is still **not** a reoptimization-within-bootstrap inferential interval. These limitations must remain in the main Results and Discussion.


## Bootstrap reoptimization: source-verified two-term matched-set decomposition

In [successful original run 46737598399](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46737598399), the genuine original 600-draw paired episode-bootstrap pilot was reproduced and decomposed on **all nine BA × candidate-proxy reference scenarios**. For each valid draw define F (frozen control assignments over original matched pseudo-event occurrences), H (identical F occurrence set with R's controls substituted on the overlap), and R (new one-to-one refitted assignments on refitted matched occurrences). The checked identity is **R − F = (H − F) + (R − H)**.

| BA | Mask | Common-occurrence control substitution H−F (pp) | Coverage and denominator residual R−H (pp) | Total rematched-minus-fixed R−F (pp) |
|---|---|---:|---:|---:|
| CISO | A | +0.285 | +0.206 | +0.491 |
| CISO | B | −0.104 | +0.279 | +0.175 |
| CISO | C | −0.269 | +0.432 | +0.163 |
| AZPS | A | +0.011 | +0.101 | +0.113 |
| AZPS | B | −0.013 | +0.097 | +0.084 |
| AZPS | C | −0.032 | +0.088 | +0.056 |
| BPAT | A | +0.002 | +0.013 | +0.016 |
| BPAT | B | +0.159 | −0.038 | +0.121 |
| BPAT | C | −0.046 | +0.004 | −0.043 |

The decomposition is **order-dependent, not a causal attribution or bias correction**. Repeated bootstrap event occurrences may reuse the original control in F but require a distinct 2023 control in R. In many draws some previously matched occurrences lose matches; control-reuse constraints and changes to the matched-only denominator are inseparable. The source-verified expanded diagnostic, pseudo-event counts, and all scientific admission caveats are preserved in [the dedicated decomposition report](C2_E2_VERIFIED_600_DRAW_MATCHING_DECOMPOSITION_RESULTS.md). No formal inferential confidence interval is claimed.


## Completed two-order bootstrap robustness and common-occurrence controls

The earlier [initial CI failure 46740050183](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46740050183) was a CSV schema-export issue triggered by a valid empty-match bootstrap row, not a source-data or calculation validation failure. Field-union CSV export and tests for both empty/valid row orderings were added; the [post-fix real 600 × 9 analysis](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46743943035) and [unit tests](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46743982518) passed.

The two possible orderings of substitution and changing the selected pseudo-event occurrence set were calculated and validated per paired draw. The symmetrized ordered-decomposition results in pp are:

| BA | A: substitution / coverage / total | B: substitution / coverage / total | C: substitution / coverage / total |
|---|---|---|---|
| CISO | +0.275 / +0.216 / +0.491 | −0.124 / +0.299 / +0.175 | −0.285 / +0.448 / +0.163 |
| AZPS | +0.004 / +0.109 / +0.113 | −0.021 / +0.105 / +0.084 | −0.040 / +0.096 / +0.056 |
| BPAT | −0.008 / +0.024 / +0.016 | +0.169 / −0.049 / +0.121 | −0.053 / +0.010 / −0.043 |

For the **identical matched pseudo-event occurrence intersection**, the historical-control substitution alone gives CISO A/B/C **+0.317 / −0.148 / −0.387 pp**, AZPS **−0.004 / −0.029 / −0.049 pp**, and BPAT **−0.019 / +0.180 / −0.059 pp**. This common-set analysis prevents changes in selected event occurrence membership *within the intersection* but remains conditioned on selected matchability.

These are **not** Shapley causal contributions, corrected selection bias, calibrated intervals, verified first-issued forecast skill, or model-ready BA geography. The full reverse/forward audit, mathematical identities, original source chain, and CI failure/recovery evidence are in [the dedicated verified report](C2_E2_VERIFIED_TWO_ORDER_COMMON_SUPPORT_RESULTS.md). The sample remains 51 original BA-event days across only 14 original episodes.
