# Retrospective extreme-heat load forecast-record discrepancies: matching coverage, spatial temperature proxies, and episode robustness in three Western U.S. balancing authorities

**Status:** Manuscript working draft, NOT submission-ready (December 1, 2026). Descriptive methodological case study; unresolved source/geographic validation gates are disclosed below.

## Abstract

**Background.** Retrospective analyses of power-system performance during extreme weather often pair event days with historical controls. Yet the resulting descriptive contrast can depend on which event days are matchable, which historical controls are assigned, and how candidate weather exposure locations are represented.

**Methods.** We investigated archived EIA-930 actual-load and day-ahead load forecast-record discrepancies for a frozen 2024 extreme-event cohort comprising 51 balancing-authority (BA) event-days across 14 episodes in California Independent System Operator (CISO), Arizona Public Service (AZPS), and Bonneville Power Administration (BPAT). Candidate daily mean temperatures were derived from three geographically unapproved ERA5 proxy constructions (A/B/C), and historical comparators were selected from qualified 2023 BA-days through one-to-one constrained matching. The reference specification required a matched BA and weekday, a same-or-adjacent-month window, observed peak loads within 10%, and daily temperature differences within 2 °C. We examined matchability, event-minus-control absolute percentage error (APE) contrasts, episode leave-one-out deletion, reoptimized control assignments, and episode resampling with forward/reverse assignment-versus-coverage accounting.

**Results.** In the reference specification, CISO matched 5/17, 6/17, and 6/17 days under proxies A/B/C, respectively; AZPS matched all 16/16 under each proxy; and BPAT matched 9/18, 10/18, and 11/18. Original day-weighted event-minus-control APE contrasts ranged from −0.309 to +1.918 percentage points (pp) across the nine BA–proxy combinations. Equal-episode contrasts ranged from −0.537 to +1.148 pp; exploratory conditional episode-bootstrap intervals spanned zero in all nine combinations. In 252 correlated original-episode deletion checks across 54 matching scenarios, 58 fixed-assignment mean-contrast signs reversed; after reoptimization of the historical matches, 33 signs reversed. A paired 600-draw episode-resampling pilot showed changes in contrasts under rematching that could be decomposed into historical-control substitution and matchability/composition terms. Their relative magnitudes and signs varied across BA and proxy constructions.

**Conclusions.** Retrospective extreme-event forecast-record discrepancy comparisons are sensitive to event matchability, historical-control assignment, and candidate spatial exposure representation. These findings motivate explicit reporting of matching coverage, event-cluster sensitivity, and assignment-versus-coverage diagnostics. They do not establish causal climate effects or operational forecast skill because source geometry and first-issued forecast vintages remain unverified.

**Keywords:** extreme heat; power systems; balancing authorities; EIA-930; ERA5; historical matching; selection sensitivity; cluster bootstrap; forecast records.

## 1. Introduction

Weather extremes pose operational challenges for electric power systems. Historical datasets often support retrospective characterization of system load and its recorded forecasts, but statistical comparisons of extreme-event days with conventional days are rarely simple. The availability of historical matches may vary systematically across temperature exposures and geography, and one-to-one matching can create competition among events for a limited set of eligible historical controls.

An analysis restricted to selected matched days estimates a conditional descriptive contrast rather than the average contrast for every observed extreme-event day. In addition to missing or imperfect exposure data, differences in reference-year control pools, eligibility calipers, spatial averaging masks, and aggregation across clustered extreme events can move both the matchable sample and the resulting numerical contrast. These are design features, not merely secondary implementation details.

This study examines a deliberately frozen 2024 cohort across CISO, AZPS, and BPAT using archived actual-load/day-ahead forecast records and 2023 comparison days. We focus on four questions: (i) how much original extreme-event data can be matched under a transparent set of constraints; (ii) how much matchability and event-minus-control APE contrast vary across three candidate ERA5 geographical exposure proxies; (iii) whether summary contrasts depend on individual original extreme-weather episodes and reoptimizing historical controls; and (iv) how much rematching-induced changes reflect substitutions among common event observations versus changes in the matched event set.

The analysis is explicitly exploratory and descriptive. Neither the candidate exposure masks nor the first issuance chronology of historic EIA-930 day-ahead values has been independently validated. Consequently, this work does not claim prospective prediction skill, anthropogenic climate-change attribution, or physically complete BA-wide meteorological exposure estimation.

### 1.1. Related research and gap

Forecasting electricity load during extreme heat and cold waves is an active research area. A 2026 *Nature Communications* study develops and evaluates a data-centered extreme-event load forecasting framework [5]. This reinforces the importance of the forecasting problem, but it also helps clarify that the present study does **not** propose or benchmark a new load forecasting algorithm. Instead, our outcome is the *retrospective discrepancy in archived BA day-ahead forecast records*, and our central methodological question concerns how source, exposure, event grouping, and historical matching choices shape that description.

EIA's official Form EIA-930 documentation defines the BA-level hourly demand and demand-forecast series [1], while explicitly noting BA-local time conventions, revision potential and data-processing qualifications. ERA5 is a well-established global atmospheric reanalysis [2], but its original publication does not certify any user-defined weather sampling mask as the operational territory of a particular BA. The broader observational matching literature distinguishes selection into a matched sample from properties of the original cohort [3], and Abadie and Imbens demonstrate that standard bootstrap inference may fail for matching estimators [4]. We cite the latter as an inference caution rather than claiming it formally establishes the validity or invalidity of this custom bootstrap scheme.

Our **proposed methodological contribution** is therefore narrower than extreme-weather forecast improvement: a source-traceable comparison of reference-event match coverage, original-episode sensitivity, historical control reoptimization, and matched-occurrence accounting across candidate weather exposures. We do not assert priority over all previously published studies; a more comprehensive topic-specific search remains necessary before novelty claims.

## 2. Materials and methods

### 2.1. Event cohort, controls, and outcome

The frozen 2024 source cohort comprises 51 BA-event-days: 17 for CISO, 16 for AZPS, and 18 for BPAT. They belong to 14 original episode groups (5 CISO, 5 AZPS, 4 BPAT). Comparison days were drawn from the qualified original 2023 historical EIA-930 pool. Event and historical control inputs were immutable across the primary analysis and all sensitivity runs.

We compute retrospective event-minus-historical-control contrasts in the source-recorded absolute percentage discrepancy between actual load and archived day-ahead forecast load (APE). We retain the source pipeline's APE definitions, rather than asserting that these values represent first-issued operational forecast errors. Differences are reported in percentage points (pp). In a matched event-day/control-day pair, let `d_i = APE_event,i − APE_control,i`. Positive values mean the event day's recorded APE is higher than the selected control's, conditional on the matching design.

**Data provenance qualification:** source-layer checks support the frozen event cohort and qualified 2023 control archive. They do not establish whether the archived `DF` values exactly reproduce forecasts available to operators before the relevant delivery day. Therefore terms such as *operational forecasting accuracy* and *prospective skill* are deliberately not used as outcome claims.

**EIA timestamp and revision caution.** The agency documents BA-local reporting time zones, hour-ending timestamps and potential revisions to submitted operating data [1]. The 2024 cohort and 2023 control pool use the source pipeline's specified UTC date convention, which has not yet been shown equivalent to BA-local operating-day assignment. In particular, a completed hourly series derived from later-published archive records must not automatically be described as a record of **first-issued** day-ahead forecast values. This is an unresolved verification requirement, not a minor wording preference.

**Reproducible UTC-to-reporting-day audit (validation gate).** Inspection of the actual analysis code confirms that source ERA5 temperature aggregates are grouped by `timestamp_utc_start.date()` across 24 UTC clock hours; source-locked events/controls are keyed by `date_utc` with matching weekday and month restrictions applied directly to these UTC-date fields. The pipeline does **not** currently establish that these observations correspond to the full local EIA reporting day for each BA. Official EIA documentation specifies hour-ending observations in BA reporting zones and local-day daylight-saving variations [1]. A separate, fail-closed synthetic-tested conversion audit has therefore been added (`scripts/c2_e2_eia930_utc_reporting_day_audit.py`; see `reports/C2_E2_EIA930_UTC_VS_REPORTING_DAY_GATE.md`). It requires historically verified BA-specific reporting zones and actual hourly source timestamps for measured checks. **No local-day cohort recomputation or revised main-table numbers have been carried out**, and the source-locked UTC-day reference results remain unchanged. ERA5 hour-start and EIA hour-ending interval semantics must be reconciled before any full local-day weather–load rerun.

**Source-pinned 2024 day-boundary sensitivity (in preparation, not a replacement analysis).** PUDL balancing-authority metadata report `America/Los_Angeles` for CISO and BPAT and `America/Phoenix` for AZPS, subject to independent historical change-record verification. To avoid the local-midnight hour-ending boundary error, the operating-day assignment uses each hourly EIA D/DF interval midpoint, `timestamp_utc_end − 30 minutes`, converted to the reporting zone, before extracting the local day; the corresponding ERA5 interval-start convention requires `timestamp_utc_start + 30 minutes` for interval pairing. Corrected UTC/local date and DST synthetic checks passed in source workflow #46984276519. Original SHA-pinned 2024 EIA hourly API artifacts can be replayed for an additional audit (`scripts/c2_e2_real_2024_reporting_day_sensitivity.py`; protocol: `reports/C2_E2_REAL_2024_REPORTING_DAY_SOURCE_PROTOCOL.md`), but this additional comparison **has not yet been admitted into Table 1**. A different local-day extreme-event cohort and 2023 controls would require separate qualification.

### 2.2. Candidate ERA5 spatial proxy exposures

Three candidate temperature representations, labeled A/B/C, were reconstructed from original ERA5 sources. The underlying audit identified 59 archive batches and 408 unique UTC dates for the relevant ERA5 source reconstruction. Temperature exposure is treated as a geographically candidate proxy, not a verified meteorological average over the legally and operationally correct BA service footprint. We examine these three representations as a sensitivity dimension; their differences cannot be interpreted as performance rankings of validated BA spatial geographies.

**Historical control-day equivalence gate (2023).** The original historical-control selection was derived from 2023 UTC calendar-day EIA D/DF records, requiring 24 valid paired hours, all hourly `0.5 ≤ DF/D ≤ 2`, and an observed-load threshold below the original 2024 UTC-day P95. Because reassigning hourly records to BA reporting-local days changes weekday/month and peak-load attributes, simply reusing the UTC-selected 2023 controls would produce a mismatched comparison. A separate SHA-pinned 2023 local-day candidate prequalification has therefore been implemented (`scripts/c2_e2_real_2023_local_day_controls_prequalification.py`); it applies local-day completeness (23/24/25 hours) and the original hourly ratio-quality rule but **does not yet apply a recalculated 2024 local-day P95**. Those source-hour results must pass their actual CI before local-day counts may be quoted. Original UTC-based Table 1 estimates remain unchanged pending event, exposure and control reconstruction.

**Exploratory separately versioned local-day P95 sensitivity (execution pending).** To avoid mixing historical and event-day conventions, a new source-pinned pipeline calculates a BA-specific nearest-rank P95 from **complete positive 2024 local-day observed-D** windows, rather than copying the original UTC-day P95. The sample denominator excludes and records any incomplete 2024 local days; it is therefore an available-case threshold, not necessarily the 366-day full-population P95. New persistent events are consecutive local-day peak exceedances lasting at least two days. Original source-complete DF requirements remain separate from the demand-only event threshold. The same BA-specific local P95 is used to pre-screen complete, hourly ratio-QC-passing 2023 local-day historical controls. This separate prospective sensitivity pipeline (`scripts/c2_e2_real_local_day_p95_preweather_cohorts.py`; see  `reports/C2_E2_LOCAL_DAY_P95_AND_PREWEATHER_COHORT_PROTOCOL.md`) **does not yet have verified resulting P95 numerics, nor local ERA5 A/B/C weather eligibility**. The original 51 UTC event days, 14 UTC episodes, and manuscript Table 1 remain source-locked and unchanged.

### 2.3. One-to-one historical matching

For each BA, spatial proxy, month eligibility window, and temperature caliper, each eligible 2024 event-day may be matched to no more than one 2023 historical BA-day; each 2023 control day may be assigned to no more than one event day within the matching run. Eligibility requires identical weekday, observed peak-load relative difference no greater than 10%, an allowed calendar-month window, and a daily-mean proxy temperature gap at or below the caliper threshold.

The reference scenario uses the **same-or-adjacent-month** window and a **2 °C** temperature caliper. Additional sensitivity combinations use same-month versus adjacent-month windows and 2/4/6 °C calipers across A/B/C and three BAs, yielding **54** matching scenarios. An assignment algorithm minimizes a load-gap-oriented cost with smaller weather discrepancy and deterministic tie-break terms. The optimizer does **not** directly minimize APE.

All nine reference scenario assignment maps were replayed exactly from original source artifacts before the subsequent rematching or bootstrap calculations. As not every event is matchable, all matched-only APE contrasts depend on the selected event subset.

### 2.4. Descriptive estimands and event-cluster robustness

We report (i) the mean of all selected event-day contrasts (*day-weighted*), and (ii) a summary that gives the original matched episodes equal weight (*episode-equal*). These should not be interchanged: they can differ because episode lengths, matchability and APE contrasts vary. Conditional episode-cluster percentile summaries resample original episodes while holding the original selected historical match assignments fixed. With only four or five episodes per BA, these percentile intervals are exploratory and do not provide calibrated uncertainty coverage.

For each matching scenario, original-episode leave-one-out (LOO) diagnostics remove one original episode and recalculate the matched-day mean. In **fixed-pair LOO**, previously assigned controls for surviving events remain unchanged. In **refitted LOO**, the matching optimization is rerun for the surviving 2024 event days using the original qualified 2023 pool. Across all scenarios this yields 252 highly correlated LOO checks, not 252 independent experiments.

### 2.5. Episode bootstrap with rematched controls

For an additional pilot, we draw the same number of original episode identifiers with replacement (four or five depending on BA). Each appearance contributes all original event days as *pseudo-event occurrences*, including repeated occurrences of an original date when an episode is sampled more than once. There are 600 draws per BA/proxy combination, with the same BA-specific seeded episode draw sequence across A/B/C. The fixed comparator reuses the original assignment for each occurrence, even when a control is repeated. The refitted comparator resolves one-to-one matching among all pseudo-event occurrences and unique historical control days within each draw.

Because these comparators impose different control reuse constraints, their difference is a diagnostic of the assignment-and-coverage process—not an isolated treatment effect of reoptimization. Draws without valid matches are counted and excluded from paired numerical means; they are not imputed to zero.

### 2.6. Common-event support and order-sensitive decomposition

To distinguish historical-control substitution from sample-composition changes, we identify pseudo-event *occurrence IDs* that are selected under both methods. Let `F` denote the fixed-assignment mean over fixed-matched occurrences and `R` the refitted-assignment mean over refitted-matched occurrences. Define `H` on the fixed occurrence set by using `R`'s historical control on common occurrences and retaining `F`'s control on fixed-only occurrences. Define `J` on the refitted occurrence set by using `F`'s historical control on common occurrences and retaining `R`'s control on refitted-only occurrences.

The accounting identities are

```text
R − F = (H − F) + (R − H)         [control substitution first]
R − F = (J − F) + (R − J)         [coverage/composition first]

symmetric_substitution = [(H − F) + (R − J)] / 2
symmetric_coverage     = [(R − H) + (J − F)] / 2
R − F = symmetric_substitution + symmetric_coverage
```

These are order-dependent accounting choices, not causal Shapley values. A separate common-occurrence-only comparison uses identical matched pseudo-event occurrence IDs under both methods, changing only their historical control assignments. The restricted common set remains selected by both algorithms and therefore cannot be extrapolated without qualification.

All valid paired-draw identities were verified to absolute numerical tolerance `1e−10` in source-locked GitHub Actions; per-draw records and summary CSVs were archived.

## 3. Results

### 3.1. Matchability varies across balancing authorities and proxy representations

Under the reference 2 °C adjacent-month design, matchability differed sharply between BAs. CISO retained five matched event-days out of 17 under proxy A, six under B, and six under C. AZPS retained all 16 event-days for every proxy. BPAT retained 9/18 under A, 10/18 under B, and 11/18 under C (Table 1). This disparity shows that the matched sample is neither uniformly representative nor equally supported across BAs. Notably, the AZPS event inclusion set does not change across the three proxy methods in the reference scenario, but control assignments can still change.

### 3.1a. Verified source-hour reporting-day sensitivity (separate diagnostic; original event cohort unchanged)

A subsequent independent date-definition audit replayed the original SHA-pinned **2024 hourly EIA-930 D/DF source artifacts**, using interval midpoints to assign hourly observations either to a UTC day or to the PUDL-metadata candidate BA reporting-local operating day. Among the 366 2024 calendar labels, complete paired D/DF UTC-day and local-day counts were **363/363** for CISO, **366/365** for AZPS and **366/365** for BPAT, respectively. Both definitions were complete for 362, 365 and 365 calendar labels. Of these same-label comparisons, the observed daily load peak differed between UTC- and local-day aggregations on **348/362** CISO labels, **294/365** AZPS labels, and **213/365** BPAT labels, respectively. These counts compare **different hourly windows assigned the same calendar label**, not changes in the underlying observed load.

The 2024 UTC archive ends at the UTC year boundary; a complete 2024 reporting-local calendar year may require additional UTC hours outside that archive, explaining some local-day edge-window incompleteness. The reporting zones (CISO/BPAT `America/Los_Angeles`; AZPS `America/Phoenix`) are taken from secondary-source BA metadata and are not yet independently certified against the historical 2024 BA reporting-zone change log. The analysis did **not** reconstruct the 2023 local-day control pool, ERA5 local-day temperatures, or the 2024 local-day extreme event cohort. Accordingly the previously reported **51 original UTC-based event BA-days, 14 episodes and nine Table 1 results have not been revised**. Full provenance, source hashes, complete-day counts and the source-locked successful GitHub run are documented in `reports/C2_E2_VERIFIED_REAL_2024_UTC_VS_LOCAL_DAY_RESULTS.md`.

### 3.1b. Verified 2023 historical control calendar-day prequalification

The original SHA-pinned 2023 EIA D/DF hourly archive was replayed separately with UTC-hour and PUDL-metadata candidate reporting-local-day attribution, using the interval-midpoint convention. Of 365 2023 calendar labels, positive paired-hour-complete days numbered **363 UTC versus 362 local for CISO**, **363 versus 362 for AZPS**, and **362 versus 362 for BPAT**. Applying the original *hour-by-hour* forecast/actual quality ratio rule of `0.5 ≤ DF/D ≤ 2.0` retained **363 versus 362 CISO days**, **358 versus 357 AZPS days**, and **362 versus 362 BPAT days**, respectively. These are **quality-screened pre-P95 candidates**, not the final historical controls: the 2024 local-day peak threshold has not been derived or applied, and the original matching analysis was not repeated. On dates whose UTC and local-day versions were both complete, the recorded actual-load peak differed for 361/362 CISO, 273/362 AZPS, and 220/361 BPAT date labels; the time windows differ, so the result is a boundary sensitivity, not a change in measured physical demand.

The [successful source-verified run #47141226540](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47141226540) (archive artifact `15743312237`) and `reports/C2_E2_VERIFIED_REAL_2023_LOCAL_CONTROL_PRE_P95_RESULTS.md` contain the complete audit and data-admission restrictions. As with the 2024 sensitivity, official 2023 BA reporting-zone change-history, first-issued D/DF archive vintages, full boundary-hour coverage, and 2024 local-day event/threshold qualifications remain unverified. None of the main nine UTC-day Table 1 matched APE estimates has been changed.

### 3.1c. Source-verified exploratory local-day P95 event cohort and pre-weather controls

A separately versioned, SHA-pinned source analysis of original 2023/2024 EIA-930 D/DF hourly records constructed candidate BA-reporting-local-calendar days using hour-ending interval-midpoint assignment. Based on the 365 complete positive-D local-day observations available for each BA in 2024 (one date per BA excluded), the nearest-rank observed-load P95 thresholds were **41,418 MW (CISO), 7,798 MW (AZPS), and 9,133 MW (BPAT)**. Above-threshold days numbered 19 per BA; retaining runs of at least two consecutive local days yielded **5 CISO episodes / 17 days, 4 AZPS episodes / 13 days, and 4 BPAT episodes / 18 days**, a total of **13 episodes and 48 event local-days**. All 48 local-day events had complete archived D/DF pairs. Quality-screening 2023 local-day D/DF records and requiring observed demand to lie strictly below each corresponding 2024 local-day P95 yielded **352 CISO, 340 AZPS and 347 BPAT** preweather historical control days (1,039 in total).

These results were verified by [source-locked CI #47156451163](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47156451163) and original source artifact hashes. They are **exploratory candidate cohorts**; no ERA5 local-day A/B/C temperature matching, historical-control one-to-one optimization, or local-day matched APE contrast has been performed. Critically, the old ERA5 A/B/C 408-date archive contains **UTC daily means**, which cannot be relabeled as BA-local means. A new BA-local exact-hour source acquisition plan is tracked by `scripts/c2_e2_local_day_era5_hourly_acquisition_plan.py` and `reports/C2_E2_VERIFIED_LOCAL_DAY_P95_PREWEATHER_RESULTS.md`. The original 51-event / 14-episode UTC baseline and Table 1 are not changed.

### 3.1d. Independently source-verified local-day ERA5 A/B/C historical matching (exploratory sensitivity)

After successful completion of **60/60 genuine ARCO ERA5 hourly data batches**, independent original-source ZIP/CSV hash verification, and strict 23/24/25-hour BA-local aggregation, **78,264 of 78,264** requested CISO/AZPS/BPAT × proxy A/B/C × UTC hourly observations were present. These reconstructed **3,261 real local BA×proxy×day temperatures** for the separately defined **48 high-load event BA-days in 2024 and 1,039 eligible historical control BA-days in 2023**. The original 51-day UTC event sample remained unchanged. Full-source evidence: [GitHub Actions #47459378981](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47459378981).

A separate source-locked one-to-one Hungarian historical match across **54 BA × proxy A/B/C × month-window × temperature-caliper** combinations passed [GitHub Actions #47464670127](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47464670127). For the adjacent-month, same-weekday, observed-load peak ±10%, candidate ERA5 local-day mean temperature ±2°C condition, the matched-day counts and mean **event-minus-control archived DF APE contrasts (percentage points)** were:

| BA | A (matched days, APE pp) | B (matched days, APE pp) | C (matched days, APE pp) |
|---|---|---|---|
| CISO (17 event days) | 8, +1.009 | 8, +1.009 | 9, +0.384 |
| AZPS (13 event days) | 13, −0.713 | 13, −0.476 | 13, −0.910 |
| BPAT (18 event days) | 8, −0.570 | 8, −0.570 | 11, +0.087 |

The spatial treatment affects *match eligibility and control selection*, not observed event APE; the BPAT proxy-C mean crosses zero while its selected matched event count increases from eight to eleven. These are neither all-event estimates nor proof of forecast model improvement. Some matching scenarios include few independently matched extreme-load episodes; uncertainty must be based on source-local event clusters, not 48 independent event days. The **actual empirical** conditional 3,000-draw episode-cluster bootstrap and fixed-matching 13-episode leave-one-out pipeline completed [GitHub Actions #47470872691](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47470872691), including original matched-pair downloads, numerical bootstrap, LOO calculations and artifact upload. All **54 of 54** conditional exploratory 95% percentile intervals include zero; this is not proof of zero effect, nor a test that accounts for re-optimization of historical control selection.

For the same adjacent-month and ±2 °C illustrative sensitivity, the **episode-equal** event-minus-control APE differences and exploratory conditional 95% percentile intervals were:

| BA | A: episode-equal APE pp [95%] | B: episode-equal APE pp [95%] | C: episode-equal APE pp [95%] |
|---|---|---|---|
| CISO | +0.798 [−1.138, +3.292] | +1.186 [−1.608, +3.762] | +0.459 [−1.138, +3.181] |
| AZPS | +0.118 [−1.693, +1.930] | −0.234 [−1.498, +1.857] | −0.422 [−1.517, +0.674] |
| BPAT | −0.934 [−2.337, +0.469] | −0.934 [−2.337, +0.469] | −0.153 [−0.765, +0.463] |

The AZPS-A descriptive **day-weighted** estimate was −0.713 pp while the **episode-equal** estimate was +0.118 pp; their sign disagreement is a consequence of different event weighting, not independent causal evidence. Only four 2024 source-local episodes underlie each of AZPS and BPAT, and five underlie CISO. The intervals condition on the Hungarian-selected historical matches and unapproved spatial proxies, and do not account for match-selection uncertainty, model structure or forecast issue-time vintage.

An independent replay and consistency audit [GitHub Actions #47479366598](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47479366598) verified all 54 archived conditional intervals and all 234 original fixed-pair event deletion diagnostics. In the illustrative adjacent-month ±2°C sensitivity, **8 of 9 BA×proxy scenarios exhibited at least one sign reversal upon removing one original source-local episode**: CISO A/B/C each 1 of 5; AZPS A/C each 1 of 4, B 0 of 4; BPAT A/B/C each 1 of 4. These are sign flips in selected **day-weighted** residual APE contrast with original controls **kept fixed**; they are not statistical tests. Because deleting a high-load episode can free historical controls for reassignment, we conducted a **separately versioned, source-verified reoptimized Hungarian deletion sensitivity** [CI #47489758809](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47489758809), with actual download, 234 empirical reassignments and archived pair-level output all successfully completed. Across the **234 distinct BA×proxy×month-window×caliper×excluded-episode** settings, **36** reoptimized post-deletion day-weighted contrast means reversed sign relative to their original full-cohort scenario; **53** experienced at least one changed historical control assignment for a commonly matched remaining event; and **62** gained at least one newly matched remaining event day relative to the fixed original assignment. These counts are scenario-level and overlap: they are not numbers of unique event days or evidence of statistically significant changes. For the illustrative adjacent-month ±2°C setting, no CISO or AZPS proxy had a reoptimized sign flip, while BPAT A/B/C each had one of four episode removals yielding a sign reversal. This indicates that the apparent sign fragility depends strongly on whether Hungarian control selection is fixed or reoptimized. The new workflow checks exact reproduction of the complete original 54-scenario matching decisions before changing event membership. An additional independent re-audit of this rematching archive is pending; no full matching-selection-adjusted confidence interval is implied.

The newly completed authentic source-event overlap audit [GitHub Actions #47493919439](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47493919439) demonstrates substantial original event-roster changes between 2024 UTC-day and reporting-local-day P95 definitions. Of the **51 original UTC BA-event date labels** and **48 local BA-event date labels**, **39 BA/date labels occurred in both lists**, with **12 UTC-only labels** and **9 local-only labels**. CISO shared 12 of 17 UTC and 17 local labels (5 unique to each); AZPS shared 10 of 16 UTC and 13 local labels (6 UTC-only, 3 local-only); BPAT shared 17 of 18 in each definition (1 unique to each). Original date-label Jaccard overlaps were **0.545, 0.526 and 0.895** for CISO, AZPS and BPAT, respectively. Among those same BA/date labels, the mean local-day minus UTC-day archived peak APE differences were **−0.534, +0.795 and −0.012 percentage points**, respectively. These values compare *different physical daily hourly windows bearing the same date label*, and must not be interpreted as a matched same-instant event effect. A separately source-locked exact-hour intersection and common-source-window consistency gate is being run [CI #47495850628](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47495850628); no physical-hour overlap metrics are claimed until that genuine data job succeeds. [Source-verified event-roster report](../reports/C2_E2_REAL_UTC_LOCAL_39_COMMON_EVENT_LABELS_AND_HOURLY_GATE.md).

The local vs UTC comparison is a **different-estimand sensitivity analysis**: both the UTC-day and local-day event sets, source-hour intervals and matched historical control selections may differ. Proxy geographic boundaries and the first-issued historical EIA DF vintages remain unverified. The originally frozen UTC Table 1 effect estimates are not overwritten. Full numerical evidence and provenance are recorded in [the source-verified 54-scenario local study report](../reports/C2_E2_VERIFIED_REAL_LOCAL_DAY_MATCHED_APE_54_SCENARIOS.md).

### 3.1e. Original physical-hour reconciliation of shared UTC and local extreme-load date labels

We independently reconstructed the original EIA-930 hour-ending D/DF records as interval-midpoint physical timestamps and compared the actual source-hour windows associated with the **39** BA-date labels common to the original UTC-day (51 BA-days, 14 episodes) and separate BA-local-day (48 BA-days, 13 episodes) extreme-event rosters. The two analyses were kept as distinct frozen event selections. The genuine-source workflow passed exact original peak-load and archived peak-APE reproduction checks and emitted a separate manuscript-ready aggregate table.

| BA | Shared BA-date labels | Mean shared original physical hours | Observed peak MW changes | Disjoint observed peak-hour timestamp sets | Mean local−UTC archived peak APE (pp) |
|---|---:|---:|---:|---:|---:|
| CISO | 12 | 17.000 (range 17–17) | 12/12 | 12/12 | −0.534 |
| AZPS | 10 | 17.000 (range 17–17) | 10/10 | 10/10 | +0.795 |
| BPAT | 17 | 16.059 (range 16–17) | 7/17 | 7/17 | −0.012 |

Across these 39 labels, the observed daily peak differs in **29** when recomputed using the respective UTC versus BA-local source-hour windows. These windows overlap but are not identical physical 24-hour observations; a changed peak therefore reflects window selection, not a change to the underlying measured hourly demand. The mean APE differences compare source-archived daily peak discrepancies on the same BA/calendar **labels**, not identical source-hour supports. They must not be interpreted as event-versus-control contrasts, prospective forecast skill, or a causal timezone effect. Different initial event membership between UTC and local rosters is separately documented above and cannot be repaired by date-label matching alone.

**Independent evidence:** [source-verified original EIA-930 CI #47555051571](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47555051571), archived artifact `15946384682`; [standalone research report](../reports/C2_E2_REAL_39_PHYSICAL_HOUR_MANUSCRIPT_RESULTS_2026_12_05.md). These are descriptive day-boundary sensitivity results and do not modify reference matching Table 1. The original historical DF issuance-time vintage and operational BA geography remain unverified.

### 3.2. Matched-only APE contrasts differ by aggregation and proxy

The reference scenario's **day-weighted** event-minus-control recorded APE contrasts are CISO +1.918/+0.995/+0.706 pp across proxies A/B/C, AZPS −0.102 pp for all three, and BPAT +0.060/−0.309/+0.553 pp. The corresponding **episode-equal** contrasts are CISO +0.927/+1.148/−0.329 pp, AZPS −0.032 pp for all three, and BPAT −0.095/−0.537/+0.532 pp. In some scenarios changing the aggregation level changes the contrast's sign; this should be understood as weighting sensitivity, not contradictory inference.

Every one of the nine exploratory **fixed-matching conditional episode-bootstrap** percentile intervals crosses zero. Given the restricted original episode counts and unmodeled match selection, these intervals do not support a claim of established statistical significance or no effect.

**Table 1 — Main retrospective matching and APE contrasts.**

| BA | Proxy | Matched event-days | Mean event−control APE (pp) | Episode-equal contrast (pp) | Exploratory conditional episode 95% percentiles (pp) |
|---|---|---:|---:|---:|---|
| CISO | A | 5/17 | +1.918 | +0.927 | [−3.470, +4.960] |
| CISO | B | 6/17 | +0.995 | +1.148 | [−2.794, +5.267] |
| CISO | C | 6/17 | +0.706 | −0.329 | [−2.930, +2.926] |
| AZPS | A | 16/16 | −0.102 | −0.032 | [−0.778, +0.738] |
| AZPS | B | 16/16 | −0.102 | −0.032 | [−0.778, +0.738] |
| AZPS | C | 16/16 | −0.102 | −0.032 | [−0.778, +0.714] |
| BPAT | A | 9/18 | +0.060 | −0.095 | [−1.761, +1.152] |
| BPAT | B | 10/18 | −0.309 | −0.537 | [−2.012, +0.436] |
| BPAT | C | 11/18 | +0.553 | +0.532 | [−0.026, +1.178] |

*Note:* The matched event-day numerator changes across some proxies. Interval endpoints are exploratory percentiles from original-episode resampling holding assignments fixed—not independent inference or confidence limits.

### 3.3. Event deletion and historical-control reoptimization

For all 54 matching scenarios and 14 original episode labels across the three BAs, **252** correlated original-episode exclusions were evaluated. In the fixed-pair deletion design, the selected mean APE contrast sign changed in **58/252** checks; on reoptimizing historical controls after exclusion it changed in **33/252**. Among those checks, CISO declined from 16/90 to 3/90, AZPS from 21/90 to 9/90, while BPAT remained at 21/72. Reoptimization caused reassignment of a historical control in at least one retained matched event for 71/252 checks and yielded newly matched event-days in 55/252 checks.

The difference between fixed and reoptimized LOO results emphasizes that event-composition sensitivity and competition among eligible historical controls are distinct but interacting features. Fewer sign reversals after rematching do not demonstrate bias correction or greater inferential certainty.

### 3.4. Episode-resampled rematching and two-order sensitivity

In the 600-draw bootstrap pilot, a matched contrast was available in 599 of 600 CISO A and B draws, and in all 600 draws for the other seven BA/proxy combinations. When reoptimized controls were compared with fixed assignments, mean paired draw-level contrasts shifted by +0.491/+0.175/+0.163 pp (CISO A/B/C), +0.113/+0.084/+0.056 pp (AZPS A/B/C), and +0.016/+0.121/−0.043 pp (BPAT A/B/C). The algorithmic differences involve control substitution and altered matched pseudo-event occurrence sets.

Symmetric averages of forward and reverse ordered decompositions show substantial variation in relative terms (Table S2). In CISO B/C, the mean control-substitution term is negative while the coverage/composition term is positive and larger. In BPAT B, the opposite sign combination arises. These components cannot be interpreted as causal channels.

**Table S2 — Symmetrized descriptive bootstrap accounting (pp).**

| BA | Proxy | Control substitution | Coverage/composition | Total refitted−fixed |
|---|---|---:|---:|---:|
| CISO | A | +0.275 | +0.216 | +0.491 |
| CISO | B | −0.124 | +0.299 | +0.175 |
| CISO | C | −0.285 | +0.448 | +0.163 |
| AZPS | A | +0.004 | +0.109 | +0.113 |
| AZPS | B | −0.021 | +0.105 | +0.084 |
| AZPS | C | −0.040 | +0.096 | +0.056 |
| BPAT | A | −0.008 | +0.024 | +0.016 |
| BPAT | B | +0.169 | −0.049 | +0.121 |
| BPAT | C | −0.053 | +0.010 | −0.043 |

Common matched pseudo-event occurrences support a more restricted check that holds event membership fixed. Their mean control-substitution differences are +0.317/−0.148/−0.387 pp for CISO A/B/C; −0.004/−0.029/−0.049 pp for AZPS; and −0.019/+0.180/−0.059 pp for BPAT. Even in this restricted comparison, results remain conditional on selection into the shared matching support.

## 4. Discussion

### 4.1. Matching coverage is substantive, not merely a sample-size detail

The major practical result is that extreme-event comparability with qualified historical data differs across BAs and candidate proxy definitions. Very low matchability in CISO means that an event-minus-control APE summary can refer to a minority of the originally designated extreme-event days. AZPS provides complete event coverage in the reference specification, yet changes in historical-control assignments can still affect robustness when episodes are omitted or resampled. BPAT lies between these cases in coverage and remains sensitive to which original episodes are retained.

Explicit coverage tables should accompany numerical contrasts; otherwise the reported conditional average can be mistakenly read as applying to the entire original extreme-event cohort.

### 4.2. Spatial exposure proxy choices affect assignment before they affect outcome interpretation

Because A/B/C candidate temperatures are not independently validated against the correct historical BA geographic boundaries, proxy differences are useful chiefly as a methodological diagnostic. In the primary design, the A/B/C definitions affect matching eligibility, competition for controls, and selection of matched events and controls. The same observed event-day APE can then contribute to different descriptive contrasts because a different historical control was selected or because the event became unmatched.

This is not evidence that one candidate mask better captures true operational meteorological exposure. It highlights the need to separately validate BA geography and temperature-source compatibility before a meteorological result is promoted to grid attribution.

### 4.3. Episode-level stability depends on the assignment algorithm

Fixed LOO and reoptimized LOO answer different questions. Fixed-pair exclusion asks whether the original selected contrast remains stable as original episode groups are removed. Reoptimized exclusion additionally changes the assignment problem among surviving events and the fixed 2023 control pool. The difference between 58 and 33 sign reversals is therefore important *as method sensitivity*, not as evidence that reoptimization produces more truthful signs.

The cluster bootstrap reproduces the same distinction on repeated pseudo-episodes. Because a repeated episode may appear more than once, fixed matching can assign the same 2023 control more than once while the refitted constrained matcher cannot. This difference is intrinsic to the diagnostic design and can change matched-occurrence denominators even if observed event outcomes are unchanged.

### 4.4. Ordered decomposition clarifies—but does not uniquely identify—the sources of numerical differences

The forward and reverse decompositions show that labeling a portion of the total difference as historical-control substitution versus matchability/composition depends on the chosen path between F and R. Averaging the paths provides a useful balanced descriptive presentation, but it is not a unique causal decomposition. In the common-occurrence intersection, holding event occurrence membership fixed clarifies how much the numerical contrast changes through historical-control substitution alone, but selection into this intersection remains endogenous to the assignment rules.

The appropriate methodological lesson is to report both the unmatched event fraction and the actual control assignment process alongside any selected matched-day summary. Reporting only one aggregate APE value conceals meaningful design variation.

### 4.5. Relationship to prior matching inference and extreme-load forecasting

The contrast between an optimized one-to-one historical matching rule and an episode-level resampling procedure requires explicit care. Abadie and Imbens [4] establish that a naive nonparametric bootstrap is not generically justified for matching estimators. Our 600-draw results are intentionally **empirical perturbation diagnostics** and do not claim their reported percentiles have frequentist confidence-interval coverage. Moreover, the present setup applies different historical control reuse rules under fixed versus refitted bootstrap assignments, so their numerical difference cannot be labeled a pure algorithmic treatment effect.

Contemporary load forecasting studies explicitly train or improve prediction models during extreme temperatures [5]. We provide a complementary diagnostic of how retrospective BA-archive comparisons respond to source and matching design, rather than an additional model benchmark. The EIA source itself warns of revisions and reporting issues [1], further constraining claims about original operational forecast issuance.

### 4.5. Scope of external validity and inferential limitations

The cohort contains only 14 original extreme-event episodes in three BAs and one principal event year compared with a qualified reference year. Episode-resampling produces simulated repetitions of these same events and cannot increase the number of independent meteorological events. Outcomes are conditioned on historical match selection; interval endpoints are not calibrated for the full assignment-selection procedure, source revisions, or exposure uncertainty. Proxy A/B/C are not validated BA-wide geographies. The first-issued archive provenance of EIA day-ahead forecast records remains unverified, limiting performance interpretation.

This project therefore should not be described as an estimate of future climate-driven grid reliability, causally attributable forecast degradation, or a validated load-prediction model. A prospective forecasting study would require verified forecast issuance vintages, genuine pre-event features and temporal evaluation designs; a climate-attribution study would require additional counterfactual climate methodology.

## 5. Conclusions

A transparent source-locked retrospective comparison of 2024 extreme-event BA-days against 2023 historical control days shows strong variation in matchability across CISO, AZPS and BPAT. Candidate ERA5 spatial proxies, episode weighting, original event exclusions, and reoptimization of competing historical control assignments materially affect selected APE descriptions. Two-order bootstrap accounting further distinguishes numerical effects of control substitution from changes in matched-event occurrence coverage, without identifying unique causal contributions. These results support a methodological reporting framework emphasizing full-cohort coverage, original episode units, explicit control reuse constraints, and reproducible source archives.

## References (targeted, verified initial bibliography)

[1] U.S. Energy Information Administration. About the Hourly Electric Grid Monitor and Form EIA-930 data notes. https://www.eia.gov/electricity/930-content/about.html (accessed 2026-12-02).

[2] Hersbach H, et al. (2020). The ERA5 global reanalysis. *Quarterly Journal of the Royal Meteorological Society* 146(730):1999–2049. https://doi.org/10.1002/qj.3803.

[3] Austin PC (2011). An introduction to propensity score methods for reducing the effects of confounding in observational studies. *Multivariate Behavioral Research* 46(3):399–424. https://doi.org/10.1080/00273171.2011.568786. Cited for general observational-matching issues; **no propensity-score algorithm was run in E2**.

[4] Abadie A, Imbens GW (2008). On the failure of the bootstrap for matching estimators. *Econometrica* 76(6):1537–1557. https://doi.org/10.3982/ECTA6474.

[5] Electricity load forecasting under extreme heat and cold waves (2026). *Nature Communications* 17, article 10041; published 2026-08-21. https://doi.org/10.1038/s41467-026-77014-0. **Author list is pending full bibliographic cross-check**; do not submit this provisional title-first reference unchanged.

The literature review remains **targeted and incomplete**; full journal-style bibliography and broader novelty assessment are pending. See `manuscript/C2_E2_VERIFIED_LITERATURE_AND_GAP_2026_12_02.md` for audited source roles and limitations.

## Data and code availability

Executable source scripts, workflow configurations, original matching checks and results reports are maintained at [Climate-Grid-Stress-Prediction](https://github.com/ys30/Climate-Grid-Stress-Prediction). The underlying source-locked verified runs include [reference Table 1](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46715342815), [LOO rematching](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46720511767), [episode bootstrap](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46730142171), [forward decomposition](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46737598399), and [two-order decomposition](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46743943035). GitHub Actions artifact retention is limited; public archival release with source manifests, permitted datasets, and reusable scripts should be prepared before submission. Confirm original data redistribution rights before archiving.

## Declarations and pre-submission checks

- **Authors and affiliations:** not finalized. Add verified authors, affiliations, contributor roles and corresponding author address.
- **Funding and acknowledgments:** not supplied. Verify and insert; do not presume funding source.
- **Competing interests and AI-assistance statement:** not supplied. Follow selected journal policy; disclose actual assistance as applicable.
- **Ethics:** not presumed; check target journal's applicable statement.
- **References:** literature search and formatted citations still required.
- **Critical verification gates:** ERA5 proxy masks matched to BA geography; historical `DF` issuance-time vintage established; original event definition and control eligibility scientifically documented and externally auditable; time-zone/date convention cross-checked.
- **Statistical presentation:** distinguish 2.5th–97.5th descriptive percentiles from formal 95% confidence intervals, avoid independent-sample interpretations for 252 overlapping LOO checks, and do not treat 600 bootstrap draws as independent events.
- **Submission status:** working draft, not an accepted manuscript, submission, validated operational forecasting study or causal climate attribution.

## Supplementary materials map

- **Table S1:** 54 BA–month-window–caliper–proxy matchability scenarios (original source artifact).
- **Table S2:** 600-draw paired, forward/reverse and symmetrized ordered decomposition with common-event support.
- **Table S3:** original 252 episode leave-one-out checks: fixed versus reoptimized historical controls.
- **Table S4:** original 600-draw per-replicate matchability, repeated pseudo-event occurrences and no-match checks.
- **Figure 1 (planned, not yet generated):** workflow for source verification, event cohort, candidate proxy exposure and matched control selection.
- **Figure 2 (generated, CI-verified):** reference matchability across BA/proxy (5/17 etc.), with original event denominators.
- **Figure 3 (generated, CI-verified):** symmetric assignment-versus-coverage decomposition of mean bootstrap differences, displayed as separated component bars with a zero baseline. Retrospective and non-causal.
- **Figure 2 and Figure 3 source archive:** [verified CI #46958136664](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46958136664), artifact `15646789275`, includes PNG/PDF/SVG figures and the two source-data CSV files. Generated files reside in the downloadable GitHub Actions archive and are not committed as image binaries to this repository.

### Figure captions (source-verified, manuscript-ready)

**Figure 2. Reference-scenario historical matching coverage across balancing authorities and candidate spatial temperature proxies.** Bars display the percentage of the original 2024 extreme-event BA-days that could be paired one-to-one with a qualified historical 2023 comparator under same-BA, same-weekday, same-or-adjacent-month, observed peak-load within 10%, and candidate ERA5 daily-mean temperature difference within 2 °C constraints. Original matched/total BA-day counts are printed beside each bar. Candidate spatial masks A/B/C have **not** been validated as true operational BA geographies; bars describe conditional historical matchability, not model skill or meteorological representativeness.

**Figure 3. Bootstrap sensitivity of archived event-minus-control forecast-record APE contrasts to historical-control reassignment and matched event occurrence coverage.** Bars display the two order-averaged descriptive components (common-occurrence control substitution and coverage/denominator residual) of the mean refitted-minus-fixed contrast for each BA/proxy combination, in percentage points. The paired source run used 600 draws of original extreme-event episodes with replacement; the counts of independent original episodes remain 5/5/4 for CISO/AZPS/BPAT. The two components sum to the total numerical contrast but are **not** unique causal contributions or formally calibrated uncertainty estimates. Frozen and refitted matching impose different control reuse constraints on duplicated bootstrap pseudo-event occurrences.

**Figure generation and availability.** Both figures are reproducibly generated from the versioned verified Markdown tables by `python -m scripts.c2_e2_manuscript_figures --out <output_dir>`. The [successful plotting and schema-validated run #46958136664](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46958136664) produced the two plots in PNG, PDF and SVG, with matching source CSV files, archived as artifact `15646789275`. As GitHub Actions artifact retention is limited, these binaries should also be deposited in a permanent, rights-cleared publication archive before submission.

### Provenance notes

Main Table 1 matches `reports/C2_E2_VERIFIED_MANUSCRIPT_MAIN_TABLE.md`. Robustness summaries and detailed caveats are in `reports/C2_E2_REOPTIMIZED_EPISODE_LOO_RESULTS.md`, `reports/C2_E2_REAL_600_DRAW_BOOTSTRAP_REMATCH_PILOT_RESULTS.md`, `reports/C2_E2_VERIFIED_600_DRAW_MATCHING_DECOMPOSITION_RESULTS.md`, and `reports/C2_E2_VERIFIED_TWO_ORDER_COMMON_SUPPORT_RESULTS.md`. Do not replace these source-locked summaries with rounded or simulated values without explicitly labeling the source.
