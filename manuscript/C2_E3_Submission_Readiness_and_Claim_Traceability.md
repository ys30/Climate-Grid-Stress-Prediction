# C2 E3 — Submission readiness and claim-to-source matrix

**Audit date:** 2026-12-06  
**Status:** Working-paper quality narrative assembled; **NOT submission-ready as an independently reproduced empirical forecast evaluation.**

## Two-track manuscript decision (2026-12-07)

- **Track A: aggregate-only evidence audit.** [C2_E3_Aggregate_Evidence_Only_Submission_Candidate.md](C2_E3_Aggregate_Evidence_Only_Submission_Candidate.md) is a distinct self-contained manuscript candidate restricted to source-committed aggregate statistics. It does not present the 142/142 signed-bias result or original duration-stratum values as independently verified. This candidate is **not declared journal-ready**: source provenance, bibliographic completeness and journal suitability still require assessment.
- **Track B: full extreme-load reliability study.** [C2_E3_Extreme_Load_Reliability_Realized_Weather_Retrospective_DRAFT.md](C2_E3_Extreme_Load_Reliability_Realized_Weather_Retrospective_DRAFT.md) retains explicitly attributed earlier date-level reports. Upgrade this version only upon recovery, SHA authentication and full per-day and episode reproduction of the archived source.
- Track A does not substitute for Track B's missing original data; neither study establishes prospective weather-vintage forecast performance, BA-mask approval, PyPSA adequacy or climate attribution.

## Decision

The available source-committed aggregate evidence is sufficient to write a transparent retrospective **evidence audit** and explain a motivating SRP discrepancy. It is **not** sufficient for a paper claiming independently reproduced day-level tail-risk diagnostics, calibrated tail confidence intervals, operational warning skill, causal climate impacts, or PyPSA grid-reliability forecasts.

A publication-ready *aggregate-only methodological case study* would require a target journal explicitly accepting the limited-source design and additional documented availability/lineage qualifications. A broader original-study submission needs the frozen archives and source/geographic checks enumerated below.

## Claim-to-source traceability

| Main-manuscript claim | Direct support currently in repository | Verification currently available | Qualification required in manuscript |
|---|---|---|---|
| 11/12 BA×target annual aggregates improve with realized weather | `results/source_only/C2_FOUR_BA_2023_2025_RETROSPECTIVE_EXPANDING_YEAR_WEATHER_VS_CALENDAR_MAE_SUMMARY.csv` | `scripts/c2_e3_existing_retrospective_aggregate_audit.py`, 12-row completeness and signs | Mean of 3 yearly MAEs; *not* 11/12 event forecasts or a blind operational forecast |
| 33/36 annual within-estimator weather-winning held-years (source-reported) | `results/source_only/C2_FOUR_BA_2023_2025_RETROSPECTIVE_EXPANDING_YEAR_WEATHER_VS_CALENDAR_MAE_SUMMARY.csv` includes 12 `weather_model_MAE_wins` counts | **33/36 is independently re-summed from the 12 source-reported win-count fields**; the 36 individual held-year MAEs/predictions have **not** been independently recomputed | Cite as source-count reconciliation only, not a fresh 36-fold result |
| SRP original Ridge year-mean peak contrast +15.178425 MW | `results/source_only/C2_2026_11_26_HUBER_VS_RIDGE_SOURCE_IMMUTABLE_DAILY_PEAK_RETROSPECTIVE.csv` | Same-estimator identity checked against calendar/weather MAEs | Distinguish year-average from pooled days and original from filtered training |
| SRP original Huber year-mean peak contrast −83.403211 MW | Same 16-row peak source CSV | Same estimator's MAE identity checked | Not proof of universal Huber superiority |
| SRP observed-high-load 142 event days and 19 original episode segments | `results/source_only/C2_2026_11_26_SRP_PERSISTENT_PEAK_HUBER_RIDGE.csv` | Six-row source summary check | Selected on actual high load; segments are not established independent weather systems |
| Same cohort Ridge +156.420306 / Huber −290.977858 MW | Same six-row persistent-event CSV | Within-estimator paired summary arithmetic and source day denominator | Different scoring cohort from annual model averages |
| Warm-tail persistent Ridge +294.857414 / Huber −266.567003 MW | Same persistent-event CSV | Source arithmetic checked; 130 days / 33 segments | Warm-tail categories can overlap other selected conditions |
| Source-flagged training exclusion changes SRP Ridge sign to −85.054114 MW | Same 16-row peak CSV, filtered training variant | Difference-in-differences **algebraic identity**, not causal identification | Only training membership changed *by specification*; exact test-row equivalence not independently verified |
| Huber underpredicted 142/142 observed-high-load days | Earlier 2026-11-26 date-level report; frozen original ZIP not presently available | **NOT independently reconstructable from three committed summary CSVs** | Attribute as previously reported; remove from abstract if submission requires entirely auditable central claims |
| Episode-duration differences (2–3 / 4–7 / ≥8 days) | Earlier 2026-11-26 duration audit report | **NOT independently reconstructable at date level** | Label historical report only; not new calibrated uncertainty |
| ERA5 weather available at operational issue time | None | **False/not verified** | ERA5 is realized candidate-area hindsight weather |
| Geography and anomaly clearance | Separate BA-year source-only audit (23/24 passed), no BA mask approval | Source-only, NOT E3 feature/BA mapping admission | Explicitly state absent authorization and negative anomalies |
| PyPSA, future SSP or physical grid reliability performance | None in E3 source summaries | Not evaluated | Exclude all inferred operational adequacy claims |

## Critical missing evidence (hard gates)

### P0: prerequisites for an independent, day-level empirical E3 paper

- [ ] Recover either original frozen full-prediction ZIP and verify exact SHA-256 against the historic immutable digest (not just a matching filename).
- [ ] Independently verify original member CSV bytes, real source-to-standardized row mapping and the complete signed-error ledger; retain unknown/unmatched source rows as reported discrepancies rather than silently dropping them.
- [ ] Recompute exact `ba × UTC day × target × estimator × event` denominators, weather/calendar matched rows and unique BA-day/episode counts, and reconcile the prior 7,626 count.
- [ ] Reproduce the exact SRP high-load 142-day signed underforecast proportion and episode-length contrasts. If mismatched, **correct the manuscript** rather than forcing agreement.
- [ ] Reconcile training-source QA flag lineage, source-negative observations, peak outliers and exact test-date equivalence between source-filtered and original training experiments.
- [ ] Deposit or otherwise provide independently accessible replication artifacts, subject to source licensing and privacy restrictions.

### P1: prerequisites for claims of deployable forecasting or grid reliability

- [ ] Obtain weather forecast vintages and publication timestamps at each *issue time*, not just realized ERA5 conditions.
- [ ] Validate demand-area weather masks against authoritative historical BA/geographic boundaries.
- [ ] Freeze an independent future or genuinely untouched spatiotemporal test cohort, selection rules, preprocessing, model choices and decision thresholds *before looking at outcomes*.
- [ ] Evaluate matched-date issued-weather vs calendar baselines and explicit alert metrics (precision/recall and error direction) with dependence-aware uncertainty.
- [ ] Complete separate PyPSA network/source validation before reporting congestion, adequacy, loss-of-load or SSP climate impacts.

## 2026-12-07 continued B restoration checkpoint

- An original-data recovery blocker is now tracked in [GitHub Issue #1](https://github.com/ys30/Climate-Grid-Stress-Prediction/issues/1), with three historical frozen ZIP hashes and bounded local search commands. The third candidate is an outer bundled ZIP with a historically reported inner event-prediction archive; its identity does not authenticate an extracted prediction ledger by itself.
- Repository GitHub Actions metadata now show recent scheduled **C2 E2 Wave 2/3 status workflows completed**, but these are **not** E3 B original source recovery or date-level model evaluation.
- Several E3-related push workflows returned `startup_failure` with **zero jobs**; this status is a runner/workflow startup outcome rather than an executed failed scientific test. The newly added source-to-original paired ledger workflow exists and is enabled, but has **not been observed passing its own synthetic tests** at this checkpoint. Avoid marking it successful until a completed run is actually verified.
- The accessible project/library search did not retrieve any of the three frozen ZIP files. Search non-detection does not prove the files are absent from the author's private local storage or backups.
- **Stop further derivative statistical tooling** until at least one real frozen ZIP is recovered, or the author affirmatively decides to fund a fresh first-principles re-execution with original source dataset availability. Otherwise retain the already source-audited aggregates and report B as provenance-blocked.
- After source recovery: verify parent ZIP digest, nested provenance (if applicable), exact CSV member bytes and explicit reviewed field mapping, then independently replicate observed-event cohorts, cross-estimator common dates, signed underforecast, LOEO/LOYO, and anomaly sensitivity. Report discrepancies rather than forcing earlier results.

## Editorial fixes before journal formatting

- [ ] Move the evidence-tier table and source-recovery limitations to a concise Data Availability / Study Limitations statement or supplement if journal word limits require it.
- [ ] Verify reference metadata, DOIs, article pages, and citation-number ordering with primary publisher records.
- [ ] Define BA acronyms and UTC-day denominators on first use.
- [ ] Ensure Figure 1 compares same-estimator weather-minus-calendar contrasts only, labels annual (year-weighted) versus selected persistent cohorts (day-weighted), and states that week-block ranges are **not** confidence intervals.
- [ ] If submitting without original ZIPs, keep the title and abstract explicitly in the category *retrospective aggregate evidence audit*. Remove any unqualified 100% underprediction or physically validated grid-risk claim.
- [ ] Obtain final author, affiliation, declaration, funding, data-license and target-journal information from the actual author; do not invent these fields.

## Reproducibility entry points

- Main manuscript: `manuscript/C2_E3_Extreme_Load_Reliability_Realized_Weather_Retrospective_DRAFT.md`
- Methods supplement: `manuscript/C2_E3_Supplementary_Methods_and_Provenance_DRAFT.md`
- Real-aggregate crosscheck: `python -m scripts.c2_e3_existing_retrospective_aggregate_audit --root . --out <new-output-directory>`
- Frozen archive recovery instructions: `reports/C2_E3_2026_12_05_FROZEN_PREDICTION_ARCHIVE_RECOVERY.md`
- Existing source-summary chart: `python -m scripts.c2_e3_srp_real_evidence_figure --root . --out <new-output-directory>`

**Interpretation:** Repository CI passing validates the code paths used, not the unavailable original date-level evidence or future forecasting skill.
