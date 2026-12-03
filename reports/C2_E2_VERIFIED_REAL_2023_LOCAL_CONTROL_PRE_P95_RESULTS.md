# C2 E2 — VERIFIED real 2023 historical control reporting-local-day prequalification results

**Verification date:** 2026-12-03. **Real source run:** [47141226540](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47141226540), conclusion `success`. **Status:** Source-locked real 2023 *pre-P95 control candidates*, NOT the qualified matched historical control pool.

The preceding [47037234536](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47037234536) failed at a **synthetic AZPS midnight hour-ending test fixture**, before any real-source execution. The test incorrectly started a 24-hour local-day fixture at 07:00 UTC instead of 08:00 UTC. Corrected by commit `4669f958`; subsequent six test contracts and original-source replay passed.

## Original source provenance

- Original 2023 GitHub Actions artifact ID `15294505301`, SHA-256 `bbcb4f280ccbf9ff1ee59b8ede39ecf6d73ecb7bbde259cd3244a2a6bcbeaf03`; verified by original ZIP SHA and CRC before reading source EIA `period,respondent,type,value` hourly D/DF observations.
- 8,760 distinct archived hour-ending keys per BA in calendar 2023. No missing hourly source records were imputed.
- Source-prescribed report-zone metadata: CISO and BPAT `America/Los_Angeles`; AZPS `America/Phoenix` (PUDL secondary source; independent 2023 historical validation pending).
- Hour-ending interval midpoint `t_end−30 minutes` determines the physical day of the hour; local daylight saving expected 23/25-hour days when relevant.
- `complete` requires exact expected hourly source counts and positive paired D/DF at each hour; `quality pass` further requires all `0.5≤DF/D≤2.0`. 2024 P95 is explicitly **not** applied yet.

## Actual verified 2023 numerical results

| BA | Archived hour-ending keys | UTC complete days | BA-local complete days | UTC pre-P95 quality-pass days | BA-local pre-P95 quality-pass days | Same labels complete under both | Same-label actual daily peak changes |
|---|---:|---:|---:|---:|---:|---:|---:|
| CISO | 8,760 | 363 | 362 | 363 | 362 | 362 | 361 |
| AZPS | 8,760 | 363 | 362 | 358 | 357 | 362 | 273 |
| BPAT | 8,760 | 362 | 362 | 362 | 362 | 361 | 220 |

Actual source hour-interval labels assigned to different UTC versus local calendar dates: CISO 2,682; AZPS 2,555; BPAT 2,682. Calendar-month differences: CISO 88; AZPS 84; BPAT 88. The corresponding weekday label differences equal the calendar-date counts. These describe **hour-to-day assignment changes**, not measurement corruption.

Conditional on both day-window definitions being complete, same calendar-label peak-change proportions are CISO 361/362 = 99.7%, AZPS 273/362 = 75.4%, and BPAT 220/361 = 60.9%. Since a same-labeled UTC and local day cover distinct hour intervals, these percentages are not observations of physical peak errors changing on the same event.

## Exact completed artifact

- Archive artifact ID: `15743312237`
- Archive name: `c2-e2-REAL-2023-UTC-LOCAL-HISTORICAL-CONTROL-CANDIDATES-NOT-ADMITTED`
- ZIP SHA-256: `61096ed8d0c28041040506b1b15cdd367dbc21e5ebd90915e6967094d4ff5b6d`
- Original uploaded size: 59,391 bytes
- [Download archived results](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47141226540/artifacts/15743312237)
- Outputs: `2023_UTC_and_reporting_local_D_DF_days.csv`, `2023_same_date_label_UTC_local_comparison.csv`, `2023_pre_P95_control_quality_summary.csv`, `scientific_admission.json`.

## Interpretation and explicit remaining gates

The real 2023 source series has now been independently aggregated to UTC and candidate BA-local reporting days. The 2023 pre-P95 quality-eligible set is **not** interchangeable with the original UTC-day 2023 matched control set, as the event-day and peak-caliper definitions change with the time window.

**No 2024 local-day P95 threshold has been applied.** The original source-locked 2024 UTC P95 was calculated from the unmodified UTC original event definition; it should not be inserted into a local-day design without an explicit preregistered rule. 2024 local-day source-year boundaries require resolution (possible missing hours outside the frozen UTC range). EIA D/DF first-issued vintages remain unverified; reporting IANA zones are supported by secondary PUDL metadata only; ERA5 A/B/C candidate BA geography remains unapproved.

The 51 source-locked original 2024 UTC event BA-days, 14 episode groups, original 2023 control membership, and nine main Table 1 descriptive matched APE results remain **unchanged**. A new local-day cohort and consistent 2023 local control set would need a separately versioned analysis and rebuilt ERA5 hourly exposures.

## Next reproducibility steps

1. Extend 2024 original source to the necessary boundary hours or define and label an interior complete-window-only subset.
2. Define and source-check a 2024 local-day observed-demand P95 using an explicit missingness policy; independently validate 2024 historical reporting zones.
3. Apply the same local-day P95 to the 2023 prequalifying records.
4. Reaggregate actual source ERA5 temperature hourly data to precisely the local-day windows and match the newly qualified events and controls with original one-to-one rules.
5. Keep UTC-day original Table 1 frozen and present local-day differences as sensitivity, not corrected ground truth.

This analysis neither confirms original issue-time forecasts nor measures prospective forecast skill or climate attribution.
