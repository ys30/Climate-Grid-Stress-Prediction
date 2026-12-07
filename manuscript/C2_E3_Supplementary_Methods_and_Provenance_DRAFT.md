# C2 E3 — Supplementary Methods and Reproducibility Matrix

**Version: 2026-12-06 | Evidence-limited draft.** This supplement distinguishes (A) reproducible checks using three real committed aggregate CSVs from (B) earlier date-level findings documented in reports whose original prediction ZIPs are not presently available. Synthetic CI fixtures are software tests, not observations.

## S1. Historical cohorts, provenance and estimands

Historical years: 2020–2025 demand sources, chronological expanding training followed by held-year testing in 2023, 2024, 2025. BAs: AZPS, BPAT, CISO, SRP. Daily targets: maximum hourly demand (peak), within-day hourly 95th percentile (p95), and arithmetic hourly mean (mean) for eligible complete UTC days. Weather source: *realized*, candidate-area ERA5. Forecast-issued weather, approved BA weather masks, a newly blind test and network adequacy calculations are **not** part of the verified study.

**Three noninterchangeable populations:**

1. `annual`: 12 BA×target rows, arithmetic mean of held-year MAEs (three years), with one rounded source CSV.
2. `peak training sensitivity`: 16 BA×estimator×training-variant summaries, each reporting year-average peak MAE for calendar and realized-weather fitted models. The two training variants are **different trained models**; excluding source-flagged records applies **only to training**, not to test rows.
3. `SRP persistent event`: six SRP-peak category×estimator summaries with source-reported day-weighted conditional MAE. Categories are cold, warm and *observed high load*; they are selected in hindsight. Event/date memberships overlap, and different denominators cannot be subtracted to infer an interaction.

Previous date-level reports refer to 52,392 original prediction rows, 15,252 model-event-day representations, 7,626 within-estimator matched calendar/weather event-day pairs and 210 nonempty event-duration summary groups. These represent different accounting keys; none gives 7,626 independent weather events or independent BA physical dates.

## S2. Error quantities and denominator conventions

For BA/date/target/estimator `i`, observed demand `y_i`, calendar fitted prediction `c_i` and calendar+realized-weather fitted prediction `w_i`:

- Calendar absolute error `AE_cal,i = |c_i - y_i|`; weather absolute error `AE_weather,i = |w_i - y_i|`.
- Within-estimator paired absolute-error difference `d_i = AE_weather,i - AE_cal,i`; negative values favor realized weather *within the same model family and sample*.
- For selected event-day cohort `G`, `DeltaMAE_G = sum_{i in G} d_i / |G|`. This is **day-weighted**, can be outcome-conditioned and is not the mean of three held-year MAEs unless those weights happen to coincide.
- For held-year groups `t = 2023, 2024, 2025`, `DeltaMAE_yearmean = (1/3) * sum_t (MAE_weather,t - MAE_calendar,t)`. It is **year-weighted**, not necessarily equally weighted by test day.
- Signed forecast error `e_weather,i = w_i - y_i`; underprediction if `e_weather,i < 0`. For a specified cohort, underforecast fraction `sum 1(e_weather,i < 0)/|G|`; mean underforecast severity `sum[-e_weather,i] over e_weather,i<0 / count_underforecast` (undefined or explicitly marked unavailable if there are no underforecasts).
- Difference between training-variant deltas:
  `(DeltaMAE_filtered - DeltaMAE_original) = (MAE_weather_filtered-MAE_weather_original) - (MAE_calendar_filtered-MAE_calendar_original)`.
  This algebra does *not* identify a causal source-cleaning or meteorological effect.

Within-estimator weather/calendar comparison is a valid pairing **without requiring a simultaneously available Ridge-versus-Huber row**. Cross-estimator comparisons require a separate explicit common-date matching assessment; the historic count alone does not prove full matching.

## S3. Event selection and nonindependence

The prior study designated persistent runs as >=2 consecutive eligible **UTC** days within the same BA, test year and historical event category. Duration labels: 2–3, 4–7 and >=8 days. Source episode IDs must not be silently reconstructed if lost; year boundaries prevent a single episode crossing into another test year. Different targets, event categories and estimator models can reuse the same BA×UTC date. Reporting distinguishes:

- model-event rows;
- BA×UTC date×target×event keys;
- BA×UTC date×target keys;
- BA×UTC date keys;
- source-defined episode IDs by BA/year/target/category.

Even distinct BA/date units can exhibit meteorological and temporal dependence. Past exploratory week-block 2.5th/97.5th percentiles are **not formal coverage-calibrated confidence intervals**, and no fresh interval is calculated from missing original rows.

## S4. Source-only verification available now

The committed evaluator `scripts/c2_e3_existing_retrospective_aggregate_audit.py` checks source counts (12 annual, 16 peak, six persistent SRP records), within-table MAE arithmetic, cross-source original Ridge agreement (allowing one-decimal source rounding), flags that disallow blind/geography admission, three-year weather-win counts, and SRP source-reported episode/day denominators:

| SRP persistent cohort | Selected event days | Source episode segments | Ridge weather−calendar MAE (MW) | Huber weather−calendar MAE (MW) |
|---|---:|---:|---:|---:|
| Cold | 95 | 31 | −266.066 | −206.447 |
| Warm | 130 | 33 | +294.857 | −266.567 |
| Observed high load | 142 | 19 | +156.420 | −290.978 |

The earlier date-level report claimed 100% signed underprediction for Huber+observed-weather on 142 observed-high-load days. **That claim is not independently recomputable from these committed aggregate CSVs** and must be cited as an earlier archived report, not as a newly verified estimate.

To regenerate the available aggregate-only audit:

```bash
python -m scripts.c2_e3_existing_retrospective_aggregate_audit \\
  --root . --out results/e3_source_recheck_new
```

The output folder must not already exist. This computation **does not train models or retrieve original day-level predictions**.

## S5. Archived original-row recovery and chain of custody

The two expected original ZIPs have previously documented SHA-256 values:

- `C2_Four_BA_20261126_EventStratified_Ridge_Huber_RealSource_Backtest.zip` — `c2b786d98a9f63043516aedd7144aa2600e2bac1613852597b27c2d0199f2d5e`.
- `C2_20261126_Persistent_Event_Duration_Signed_Error_Repro.zip` — `ddfd96bde7405a2ea9b28fa9df9cae4897739440614227704f0b246b34b9e0d8`.

**None was recovered during this supplement preparation.** See `reports/C2_E3_2026_12_05_FROZEN_PREDICTION_ARCHIVE_RECOVERY.md` for local SHA-based archive discovery, ZIP CRC and path-safety intake, byte-preserving CSV extraction, and re-verification of an exported CSV against the exact frozen ZIP. A caller-supplied digest of a newly normalized CSV is **not** independent original-source authentication.

For the original episode-day scorer, standardized columns are `ba,utc_day,target,estimator,event,episode_id,actual_demand_mw,calendar_prediction_mw,weather_prediction_mw,source_flagged`. Such a normalized CSV requires an independently auditable **row-by-row mapping from the frozen source archive**, including source anomalies and episode membership; no fabricated imputation, synthetic row substitution or silent unmatched-day deletion is permitted. The scorer currently labels its output `normalized_csv_descriptive_audit_only_unverified_source` until lineage is independently verified.

## S6. Claims/admission checklist before external submission

| Item | Current status | Required next evidence |
|---|---|---|
| 11/12 annual BA×target groups lower source-year-mean MAE | Source aggregate checked | Preserve CSV and exact checking code in released supplement |
| Ridge +15.178 vs Huber −83.403 SRP annual peak contrast | Source aggregate checked | Do not claim same-error influence across estimators |
| SRP 142-day/19-episode source conditional MAE contrasts | Source aggregate checked | Recover independent row-level sample membership |
| 100% Huber conditional underprediction on observed high-load days | Earlier report only | Authenticate frozen ZIP and recompute signed errors |
| Relative robustness of Ridge/Huber under source-flagged training exclusion | Source aggregate checked, noncausal | Audit exact source dates, training memberships and fold errors |
| Issued-weather forecast skill and blind validation | Not tested | Register independent evaluation with forecast issue times |
| BA weather geography and negative-source demand anomalies | Not approved | Operator/geographic provenance and source adjudication |
| PyPSA adequacy, SSP changes and climate attribution | Not evaluated | Separate validated network/weather/scenario experiments |

**Interpretation warning:** This manuscript can currently present evidence-bounded retrospective error diagnostics, not operational grid reliability, climate-change causality or an executed future-climate PyPSA forecast.

## S7. Full-B original-data paired Ridge-versus-Huber design

A separate executable diagnostic (`scripts/c2_e3_b_matched_estimator_contrasts.py`) has been added for the **full B study only**. It uses the previously defined normalized within-estimator paired source ledger, then compares Ridge and Huber *on their common support*, requiring identical `BA × UTC date × target × event` keys with identical observed source values, event episode IDs and source QA flags. It reports total source event-day keys and **matched**, **Ridge-only**, and **Huber-only** keys, so an apparent estimator comparison cannot silently change the cohort. On retained keys it reports within-estimator weather-minus-calendar delta MAE for each model and their difference, in addition to the same-date weather-model MAEs and underforecast fractions.

The source cohort of 7,626 rows counts **within-estimator weather/calendar pairs** and does not guarantee that every row has a Ridge–Huber counterpart. If two estimators are not both present for the event key, the case is reported in coverage but excluded from direct cross-estimator numerical contrasts. The full analysis is descriptive, not a causal treatment estimate, and **does not assert episode independence or a confidence interval**. All source weather remains realized retrospective ERA5.

**Episode influence diagnostic.** After retaining the exact common-date cohort, the implementation additionally removes one complete source-defined episode at a time **from both estimators simultaneously**, then recomputes the mean difference of their two weather-minus-calendar absolute-error improvements. Its output records excluded matched days, remaining cohort size, change in the matched contrast, sign reversal count and maximum absolute leave-one-episode-out change. The primary estimate is unchanged; this is a descriptive influence analysis and not a new bootstrap confidence interval. A group with fewer than two sourced episodes reports the leave-one-episode-out statistic as unavailable rather than treating zero observations as a new result. The source episode labels must be authenticated and the test-year boundary retained before using this diagnostic for B's empirical findings.

Only synthetic tests presently validate the new algorithm; it has **not been run on the recovered original 7,626-row source ledger**, which remains inaccessible. The CLI requires the normalized CSV content digest but reports its provenance as unverified against an original frozen archive. Source-byte lineage must be established separately before using the outputs as B paper results.

Example (only after original ZIP recovery and source-to-standardized mapping):

```bash
python -m scripts.c2_e3_b_matched_estimator_contrasts \\
  --csv /path/to/verified-normalized-ledger.csv \\
  --sha256 <exact_sha256_of_that_csv> \\
  --out results/e3_recovery/b_matched_estimator_diagnostics.json
```

### S7.1 Held-year common-support diagnostics (2026-12-07)

The matched-date Ridge/Huber B analysis now additionally stratifies **the exact intersection of model/date/event keys by historical test year**, reporting each year's matched-day count and Ridge and Huber within-estimator weather-minus-calendar MAE deltas. It performs leave-one-test-year-out (LOYO) sensitivity by removing *both estimators' records for that year* and recomputing the descriptive cross-estimator contrast on all remaining matched days. This addresses a different fragility from LOEO: a single inspected test year may drive an apparent overall pattern even if no single episode does.

Annual matched-event-stratum MAE here is **day-weighted within the selected event cohort**, not the previously committed arithmetic mean of three whole-year held-year MAEs. The original years 2023–2025 are all inspected, and these stratifications remain descriptive with **no independent test or calibrated confidence interval**. New year-level numerical results cannot be claimed before authenticated original per-day records are recovered and reconciled. Synthetic tests cover opposite-signed year strata and year deletion.
