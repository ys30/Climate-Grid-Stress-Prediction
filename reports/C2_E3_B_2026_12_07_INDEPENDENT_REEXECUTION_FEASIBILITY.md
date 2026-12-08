# Paper B — verified feasibility of an independent EIA-930 × ERA5 re-execution

**Checked 2026-12-07.** This report inspects repository source/data/workflow inventory, not recovered raw model data. **No new regression model has been run.**

## Repository-backed facts

| Evidence asset | Present | What it can and cannot support |
|---|---|---|
| `data/source_only/FERC714_Respondent_IDs_historical_tdeetjen_84f14fa.csv` | yes; approximately 20.6 KB | Historical FERC714 respondent lookup. Not 2020–25 BA × UTC hour demand observations. |
| `data/source_only/PUDL_ferc714_respondent_csv_xbrl_glue_97874c2.csv` | yes; approximately 6.5 KB | FERC714 respondent crosswalk. Not original Ridge/Huber forecasts. |
| `data/external_reference/CISO_2024_reported_DF_monthly_BA_Scorecard_2026-11-27.csv` | yes; 729 bytes | A monthly reference excerpt for one BA/year, not four-BA daily weather–demand training data. |
| `results/source_only/` 12-row BA×target annual summary, 16-row peak-model sensitivity and six-row SRP persistent summary | yes | Source-committed aggregate evidence with automated consistency checks; not date-level prediction ledgers. |
| `src/c2_six_year_hourly_archive.py` | yes | Builder requiring **72 actual monthly source manifests plus source CSVs** and integrity reconciliation. It expressly marks historical candidate BA geography as **not approved** and `model_training_eligible=False`. |
| `scripts/c2_e3_source_to_joint_admission.py` | yes | Separate source-only and joint weather-demand admission gates; even candidate joint CSV-byte checks do **not** promote geographic approval, training authorization or prospective skill. |
| `scripts/c2_e3_b_matched_estimator_contrasts.py` and `scripts/c2_e3_original_episode_day_signed_error.py` | yes | Evaluation routines that require original paired predictions; they cannot generate absent forecasts or train models. |

**Conclusion:** A new four-BA numerical re-execution cannot honestly be claimed to have occurred from the data *currently committed in this repository*. The historical full-source 72-month panel was previously reported as built from real source-month ZIPs, but its necessary original complete month inputs are not in this checked repo inventory.

## Github Actions artifact metadata

The latest paginated GitHub Actions artifact metadata lookup enumerated **693** entries (7 pages). Available E3-named artifacts are small *aggregate crosschecks, source-status reports or manuscript figures*, not recovered original 52,392-row prediction ZIPs or a verified 7,626-row ledger. Large available archives were observed for **BPAT FERC714 source-data investigations**, which are not substitutes for the E3 four-BA demand/weather/prediction panel. Artifact names and sizes are only metadata; no claim of inspecting internal bytes of all 693 artifact archives is made.

Recent E2 Wave 2/3 *status* workflows succeeded (2026-12-07), while some C2 phase/episode workflows returned `startup_failure` with zero jobs. None of these statuses imply fresh E3 model results.

## Route decision and exact steps

### B1: independently recover the frozen November 26 result

First seek the SHA-pinned historical original experiment archives identified in [GitHub Issue #1](https://github.com/ys30/Climate-Grid-Stress-Prediction/issues/1). Re-authenticate original ZIP bytes, inspect source CSV schemas and trace normalized per-event, per-estimator pairs. Recompute the 7,626 within-estimator pair count; differentiate it from number of unique dates, matched Ridge/Huber cases and episode segments. Independently reproduce reported 142/142 SRP high-load Huber underforecast (or correct it). This validates *replication of the previously inspected descriptive study only*.

### B2: separately design and execute a new original-source study

1. **Acquire original data with recorded byte hashes and source timestamps:** each relevant 2020–25 EIA-930 BA hourly demand vintage and ERA5 grid/time coverage (or truly issued weather forecasts for a different prospective claim).
2. **Verify source + temporal alignment:** UTC hour-start vs hour-ending, complete UTC days, missingness, negative demand and source-different vintage discrepancies; do not silently delete flagged AZPS observations.
3. **Resolve geographic validity:** historical BA operating territory or defensible proxy masks with a documented admission rule. Existing candidate geography is not scientifically approved.
4. **Freeze the independent analysis plan:** target daily peak, p95, mean; model specifications, training-year spans, outcomes and event thresholds. The already inspected 2023–25 test years cannot become blind again. Choose a genuinely uninspected evaluation period for confirmatory analysis, or label retained years development/retrospective.
5. **Fit from original inputs:** calendar-only Ridge/Huber and realized-weather versions within exact BA×target×held-year folds; archive model prediction rows, coefficients/settings, original observed targets, timing, source anomaly flags and model-input hashes.
6. **Reconcile denominators before interpretation:** all BA/UTC days, model fits, within-estimator calendar/weather pairs, cross-estimator common dates, persistent cold/warm/high-load episodes and overlapping categories.
7. **Evaluate descriptive and confirmatory metrics separately:** MAE, signed bias, underforecast fraction, duration cohort and LOEO/LOYO; only calibrated uncertainty if dependence-aware methods and an untouched evaluation cohort support it.
8. **Register new provenance/experiment identifiers:** never claim these newly trained results reproduce byte-for-byte historical Nov 26 model predictions, even if some means happen to match.

A public source-only BA-year status of 23/24 is a **different gate** from E3 joint EIA×ERA5 model eligibility and does not authorize this transition.

## Manuscript disposition

- **Current B manuscript:** [full draft](../manuscript/C2_E3_Extreme_Load_Reliability_Realized_Weather_Retrospective_DRAFT.md), now with Sections 4.5 and 5 in logical order and the B1/B2 route distinction.
- **Claim-level gates:** [submission readiness matrix](../manuscript/C2_E3_Submission_Readiness_and_Claim_Traceability.md).
- **Provenance-blocked item:** [GitHub Issue #1](https://github.com/ys30/Climate-Grid-Stress-Prediction/issues/1).

**Decision:** Pursue B1 first if a frozen ZIP is obtainable. If not, pursue B2 *only after* acquiring and verifying the complete model source panel and approving research geography; otherwise continue a clearly labeled aggregate evidence audit without invented new experiments. No real original ZIP was recovered by this report.

## B2 acquisition attempt: live EIA-930 four-BA source pilot

**Initiated 2026-12-07:** GitHub Actions [run #47927736926](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47927736926), workflow `.github/workflows/c2-e3-b2-real-eia930-source-pilot.yml`, directly runs existing `src/c2_eia930_probe.py` against the EIA API v2 `electricity/rto/region-data/data` endpoint. It requests **four BAs × 24 hour-ending UTC periods** from `2024-07-01T01` through `2024-07-02T00`, for *reported demand D only*. The pilot is source-only and uses an already inspected historical date for acquisition diagnostics—not a model-test result.

On successful live retrieval, the action uploads the actual 96 BA-hour API data rows and per-BA source response hashes, duplicate/missing/nonfinite checks, provenance manifest and explicit no-ERA5/no-model-admission labels as a short-retention artifact. An absent API key, provider failure, missing periods, or any BA coverage gap causes the run to **fail closed** after preserving its diagnostics where possible. It does not silently fill missing demand.

At manuscript-update time the new run was **queued; no actual API-returned observations were yet confirmed**. The artifact, when/if published, must be read and checks independently verified before claiming EIA-930 source recovery. This 24-hour D-only pilot is far short of the 72 months of authentic four-BA source panel needed for full B2 model re-execution; it does not validate candidate-area ERA5 geography or weather vintage.

## December 7: empirical source acquisition milestone and full-month scale-up

**Verified actual source acquisition:** GitHub Actions [run #47927736926](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47927736926) succeeded. Logs report all **four** AZPS/BPAT/CISO/SRP EIA-930 reported D series each returned **24** hour-ending records for the UTC day 2024-07-01; total **96** source rows with complete UTC hour coverage, no missing, duplicate, or invalid values in that pilot. The uploaded artifact is [#16109965077](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47927736926/artifacts/16109965077), with a reported source CSV SHA-256 of `8bffda5db576a5be29d1a53e3defa62a2d93b6d6a5d1e3b796574e0ce5a9955b`. This SHA was reported by the GitHub runner, **not independently recalculated by the present report after downloading artifact bytes**. Source date was inspected historically and no blind evaluation can be inferred.

**Next live step triggered:** [GitHub Actions #47935178704](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47935178704) invokes `scripts/c2_e3_b2_acquire_real_eia930_month.py`, to fetch and archive **July 2024** reported demand D for the same four BAs, totaling **4 × 744 = 2,976** expected original BA-hour rows. This month contains no partial-year or incomplete-month assumption; its inclusive EIA hour-ending labels span `2024-07-01T01` through `2024-08-01T00`, mapped to UTC interval starts July 1 00 through July 31 23. Each BA's original API response JSON is archived byte-for-byte and hashed, while missing and nonpositive load observations are preserved and separately counted, **not omitted or imputed**. The resulting CSV and manifests are uploaded to an Actions artifact on success (or diagnostic status artifact on failure).

At this report update, full-month CI was **queued and its acquisition outcome is unknown**. Code unit tests are only synthetic parser checks. Any month source data remain EIA-only: ERA5 hourly joint coverage, historical BA geography, original vintage and prospective time-availability still block model fit and causal/prospective claims. After full-month success, expand to other months using bounded, rate-conscious API batches and durable source manifests instead of attempting a 72-month untracked one-shot download.

## December 7 continuation: verified July and Aug–Dec acquisition

**Real completed monthly source, not a synthetic test.** GitHub Actions [#47935178704](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47935178704) completed successfully. The four BA (AZPS, BPAT, CISO, SRP) each returned all **744 original EIA hour-ending D records**, for a total of **2,976/2,976 July 2024 BA-hour records**. Runner checks reported **zero missing and zero nonpositive** observed demand values in this particular month. The generated EIA-930 four-BA monthly CSV SHA-256 (runner-reported) is `03e6db4d9ee958ae743db32e2ee3e0ca782a4edff6b08d51e0617ca930c764f5`. This digest is recorded from the workflow log, not independently calculated by the present report from downloaded artifact bytes. Four individual original API response JSON files, the derived source CSV, and acquisition manifest were stored as a GitHub Actions artifact with limited retention.

**Next live acquisition triggered:** [run #47938351704](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47938351704) runs five bounded matrix jobs, one per month **August–December 2024**, with at most two concurrent jobs. All months independently request the four official reported-D series, store complete original API responses and per-response SHA-256, count missing and nonpositive values **without removing them**, and fail their job if the complete month or byte hash integrity is absent. Expected BA-hour counts across the five months are 2,976 + 2,880 + 2,976 + 2,880 + 2,976 = **14,688**; with verified July, the July–December target is **17,664** total BA-hours. These are target row counts, **not yet observed Aug–Dec retrieval results**. At documentation time the matrix run was queued.

All source records are retrospectively fetched 2024 demand observations and do not certify the original publication-time vintages. **Do not call July–December six-month source ingestion a six-month ERA5 × EIA prediction experiment**: there are no admitted weather joins, historically approved BA-area geometry, trained new B2 Ridge/Huber fits, independently reproduced Nov 26 original predictions, or blind test results.

## December 7: 2024 H2 six months verified; 2024 H1 initiated

The [Aug–Dec five-month action #47938351704](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47938351704) **completed successfully**: all five independent month jobs passed. Their GitHub runner checks reported:

| 2024 month | Four-BA real BA-hour rows | Missing original source values | Nonpositive source values | Source CSV SHA & four original API JSON hashes |
|---|---:|---:|---:|---|
| July, earlier [run #47935178704](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47935178704) | 2,976 | 0 | 0 | July source CSV SHA reported; archived original JSON |
| August | 2,976 | 0 | 0 | Verified |
| September | 2,880 | 0 | 0 | Verified |
| October | 2,976 | 0 | 0 | Verified |
| November | 2,880 | 0 | 0 | Verified |
| December | 2,976 | 0 | 0 | Verified |
| **Total July–December** | **17,664** | **0** | **0** | Runner-side source integrity passed |

The five new month artifacts are GitHub Actions uploads for the five independent jobs. The source CSV and original response JSON hashes were verified **in the runner** against their accompanying files. This report has **not independently downloaded and re-hashed all five artifacts**. No model fitting, ERA5, published issue-time vintage, source geography approval or blind prediction evaluation can be inferred from successful EIA-demand acquisition.

**2024 January–June acquisition now initiated:** [GitHub run #47939862175](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47939862175) contains six monthly jobs, including leap February. The *target* is four BAs × 182 days × 24 = **17,472** hourly records. If they all pass, January–December will total **35,136** BA-hours for 2024. These January–June records **were not verified at the time of this entry**, when the workflow was queued.

**Source preservation priority:** Current GitHub Actions artifacts expire after their configured 30-day retention. For durable reproducibility, migrate permitted original EIA source snapshots and month manifests to stable versioned research storage before artifacts expire, and re-verify byte hashes on transfer. Do not confuse successful historical API retrieval with original publication-time vintage authenticity, and do not admit EIA–ERA5 weather–demand training while its geography/QA gates remain unresolved.

## December 7: source preservation gate implemented (not yet executed)

Because source-only GitHub Actions artifacts are configured for 30-day retention, the repository now includes `scripts/c2_e3_b2_reconcile_2024_original_months.py` and `.github/workflows/c2-e3-b2-archive-verified-2024-source.yml`. The latter is configured to be invoked after the six-month Jan–Jun acquisition workflow completes successfully or via manual dispatch. It downloads **specific** original source artifacts from July run `47935178704`, August–December run `47938351704`, and January–June run `47939862175`; it does **not** treat an artifact name as sufficient proof.

The source-year gate independently rehashes the original four EIA API response JSON files and the monthly derived source CSV for each of the 12 months, checks original source month identity, exactly `4 × 24 × days` distinct BA/UTC-hour records, hour-ending to hour-start alignment, zero dropped rows, and consistency of missing/nonpositive flags with original reported values. **Missing or nonpositive source values are retained**, not forbidden. The expected year total is **35,136** original four-BA hours for leap-year 2024. A source-only year manifest records the original response hashes and CSV hashes, and the workflow creates 12 ZIPs plus the manifest. If every check succeeds, it is configured to preserve a permanent immutable-by-policy (no overwrite in workflow) **GitHub Release** tagged `c2-e3-b2-eia930-2024-original-source-only-v1`. The workflow does not overwrite an existing release; uploading or replacing a release outside this workflow remains subject to ordinary repository permissions and GitHub policy.

**Important temporal evidence:** when this line was written, January–June run #47939862175 was still **queued**, no year-wide comparison ran, and **no annual release has been created or verified**. The release mechanism is therefore a prepared conditional reproducibility route—not an already archived complete-year source. The sources are historical EIA-reported D queried now, not historical publication-vintage snapshots, not ERA5 observations, not a verified BA-area temperature panel, and not forecast training evidence.

## December 7 late checkpoint: complete 2024 real source archived; 2023 acquisition launched

**2024 source-year complete and preserved.** All six Jan–Jun month jobs in [#47939862175](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47939862175) passed. After the July–December source successes, the 12-month raw-API/derived-CSV/UTC-hour/flag integrity gate [#47944596742](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47944596742) completed **successfully**. GitHub confirms the permanent source-only release [`c2-e3-b2-eia930-2024-original-source-only-v1`](https://github.com/ys30/Climate-Grid-Stress-Prediction/releases/tag/c2-e3-b2-eia930-2024-original-source-only-v1), with **12 individually archived monthly original-source ZIPs plus the 2024 SHA-256 year manifest** (13 assets). Annual total: **35,136 four-BA UTC hourly reported-D source rows**, from 366 × 24 × 4. This is EIA reported actual-demand source acquisition, **not** weather join, model training or original prediction re-execution.

**Next original-source year started.** [2023 12-month EIA-930 matrix #47948905240](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47948905240) was triggered, targeting **35,040** four-BA hourly observations (365 × 24 × 4). It reuses the same real EIA API acquisition program and preserves individual month source JSON bytes, CSV hashes, UTC alignment and missing/nonpositive anomalies. The corresponding [2023 archive workflow](https://github.com/ys30/Climate-Grid-Stress-Prediction/blob/main/.github/workflows/c2-e3-b2-archive-verified-2023-source.yml) is configured to run only upon a successful entire 12-month matrix, then rehash all originals and conditionally create a non-overwriting `c2-e3-b2-eia930-2023-original-source-only-v1` GitHub Release. The shared annual verifier gained a `--year` option; its default remains 2024.

**Do not claim 2023 complete yet:** at this checkpoint the acquisition run was queued and no authenticated 2023 source-year release existed. Some 2023 months could contain actual missing or nonpositive values; these are to be counted and retained, not disqualify correct raw-source integrity by themselves. Neither year is an independently approved ERA5 geographic temperature match or blind forecasting dataset. The earlier missing November 2026 B1 frozen prediction ZIPs remain a separate recovery problem.

## December 8 checkpoint: verified 2023 release, initiated 2022

- **2023 source-year completed:** [GitHub Actions 2023 source matrix #47948905240](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47948905240) completed successfully with **all 12 real source-month jobs**, and [annual source archive validation #47951417325](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47951417325) completed successfully. The actual [2023 original-source-only Release](https://github.com/ys30/Climate-Grid-Stress-Prediction/releases/tag/c2-e3-b2-eia930-2023-original-source-only-v1) contains 12 archived monthly ZIPs and the annual SHA-256 manifest (13 assets). Complete-year expected and reconciled BA-hours are **35,040**.
- **2024 remains complete:** 35,136 BA-hours; [2024 original-source-only Release](https://github.com/ys30/Climate-Grid-Stress-Prediction/releases/tag/c2-e3-b2-eia930-2024-original-source-only-v1). Thus **70,176 total four-BA EIA-930 source-hour records across 2023+2024** have passed the source-only annual archive gate, not weather/model admission.
- **2022 initiated:** [GitHub Actions #48106030021](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48106030021) consists of 12 separately checked months of actual EIA-930 reported D, target **35,040 BA-hours**. A separate 2022 conditional annual archive gate `.github/workflows/c2-e3-b2-archive-verified-2022-source.yml` will download all 12 real month packages, independently verify original API JSON/derived CSV bytes and UTC-hour anomalies, and only on passing that gate publish a distinct non-overwriting 2022 source-only Release.
- **State at this update:** 2022 run is **queued**, 2022 rows are not yet verified, and no 2022 Release is claimed. Annual source data are retrospectively requested EIA reported D; they are **not verified original publication-time snapshots**. Authentic EIA-930 observations alone still do not satisfy ERA5 hourly join/BA historical geography admission or enable independent B2 training or B1 historical frozen prediction recovery.

## December 8: three actual EIA source years now archived; 2021 started

**2022 real data and permanent release confirmed.** [2022 source collection #48106030021](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48106030021) passed all 12 independent month jobs. [2022 year reconciliation and Release #48106371793](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48106371793) also passed. The actual [2022 original-source-only Release](https://github.com/ys30/Climate-Grid-Stress-Prediction/releases/tag/c2-e3-b2-eia930-2022-original-source-only-v1) contains 13 assets: the SHA-pinned annual source manifest plus 12 individual monthly ZIPs of observed EIA reported D source responses and derived BA×UTC-hour data, totaling **35,040** source BA-hours by yearly UTC calendar. This is **not** an ERA5-source join or model replication.

Consequently, **2022–2024 comprise three complete archived annual EIA source panels**, totaling **105,216** real four-BA UTC BA-hour records (35,040 + 35,040 + 35,136). The release tags are `c2-e3-b2-eia930-2022-original-source-only-v1`, `c2-e3-b2-eia930-2023-original-source-only-v1`, and `c2-e3-b2-eia930-2024-original-source-only-v1`. The counts reflect **all monthly EIA source reporting hours**; source-vintage eligibility and year-to-year changes in BA territory are not certified.

**2021 acquisition launched, not yet verified:** [2021 source matrix #48110193954](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48110193954) has 12 source-only month jobs, targeting **35,040** original EIA reported-D BA-hours. Conditional `.github/workflows/c2-e3-b2-archive-verified-2021-source.yml` rehashes and checks all twelve before creating an annual source-only Release; no 2021 source-year completion is claimed at this checkpoint (queued). Remain focused on archived source acquisition and ERA5 spatial/temporal admission rather than reinterpreting fresh downloads as reproductions of original November 2026 frozen model ZIPs.

## December 8: 2021 original-source gap independently diagnosed; 2025 source collection initiated

The [2021 source matrix #48110193954](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48110193954) ended in **failure**: **11 monthly authentic source jobs succeeded**; November did not. Consequently, the 2021 annual Release workflow **skipped**; do not claim 2021 is a complete or fully archived BA-hour source year.

The independently triggered [November 2021 source diagnostic #48111822369](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48111822369) succeeded, preserving four original EIA response JSON files and hashes in [artifact #16189468521](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48111822369/artifacts/16189468521). It found **CISO missing a single original EIA hour-ending UTC `2021-11-07T06` (corresponding hour-start `2021-11-07T05`)**, so CISO returned 719 rather than expected 720 November hours. AZPS, BPAT and SRP returned 720/720 label rows apiece, but each included **one original EIA reported D value that is null** (not an absent hour). The cause of the missing label is not yet established, and near-DST coincidence is not proof of causation. The raw source response has not been imputed or upgraded to verified complete-month model evidence. [Track provenance and missingness remediation in Issue #2](https://github.com/ys30/Climate-Grid-Stress-Prediction/issues/2).

Separately, the [2025 source matrix #48111867360](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48111867360) was initiated, targeting **35,040** four-BA EIA reported-D UTC-hour rows over 12 actual monthly API calls. The matching 2025 Release workflow only publishes after each month and the whole-year hour/source-byte verification pass. **At report update the 2025 run was queued**, so these 35,040 rows are a target, not an achieved result. B2 still lacks independently approved historical BA weather geography and complete real ERA5 joins, and the old B1 prediction ZIPs remain unavailable.
