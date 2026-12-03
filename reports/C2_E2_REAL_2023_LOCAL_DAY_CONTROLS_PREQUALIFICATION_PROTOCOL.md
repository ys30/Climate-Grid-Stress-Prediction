# C2 E2 — Source-pinned 2023 historical control BA-local-day prequalification

**Status:** Implemented original EIA source replay; verified numeric values must be read from successful CI run. **This is not the final 2023 local-day historical matching control pool.**

## Why this is needed

The verified real 2024 time-window analysis (run [46984553783](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46984553783)) established that assigning original 2024 EIA-930 D/DF hours to UTC versus BA-local reporting calendar days can change daily peak values. Fair comparison to the source-locked UTC-day 2024 event matching requires the **2023 controls to be rebuilt under the same day definition**, not a mixture of UTC 2023 and local 2024.

The previously existing 2023 source control selector `scripts/c2_e2_export_real_2023_controls.py` explicitly groups 24 UTC interval-start hours. Its original qualified controls are valid for the UTC reference analysis, but cannot be substituted unmodified into local-day matching.

## New auditable first stage

- Original 2023 EIA D/DF source artifact **15294505301**; immutable source SHA-256 `bbcb4f280ccbf9ff1ee59b8ede39ecf6d73ecb7bbde259cd3244a2a6bcbeaf03`.
- Script `scripts/c2_e2_real_2023_local_day_controls_prequalification.py` reuses the original-source `zipped_csv` validator, including ZIP CRC and archived CSV member `source/eia930_D_DF_hourly.csv`. There is no public network data swap or fabricated hour.
- Hour-ending timestamp `t_end` is assigned to the UTC or reporting-local date by its physical interval midpoint `t_end−30min`, accounting for midnight 00:00 and DST fold.
- PUDL secondary metadata: CISO/BPAT `America/Los_Angeles`; AZPS `America/Phoenix`. These have not yet undergone independent 2023 historical change-log confirmation.
- Both UTC and local-day 2023 cohorts have 365 *date labels per BA*. Local DST transition dates may have 23 or 25 expected hourly source periods.
- Missing, nonpositive or duplicated D/DF observations cannot be imputed or admitted. Full-day quality gate additionally requires `0.5 ≤ DF_hour/D_hour ≤ 2.0` for **every hour** of the local operating day.
- For each complete-quality day, descriptive 2023 daily actual and archived DF peaks and APE percentages are generated and a BA-level quality summary is produced. **P95 2024 event threshold filtering is explicitly NOT applied.**

## Scientific interpretation

All prospective local-day controls remain **candidate records, not admitted final controls**. The original control selection additionally requires the source-qualified 2024 peak threshold, and the 2024 local-day event cohort and episodes must be independently reconstructed before matching. A source-issued historical D/DF vintage check and BA reporting-zone authoritative historical verification are still open.

The local-day 2023 archive may lack the hours from outside the UTC calendar-year archive required to complete Jan 1 or Dec 31 local-day windows. Any affected edges should be labeled **source boundary coverage**, not necessarily missing actual EIA reporting.

## Verification and intended outputs

Real source workflow: `.github/workflows/c2-e2-real-2023-local-control-prequalification.yml`.

Synthetic tests: `tests/test_c2_e2_real_2023_local_day_controls_prequalification.py` exercise UTC/local mismatch, local midnight, DST 23/25 expected hours, complete D/DF pairing, bad forecast/actual ratio and separation from P95 admission.

Artifact files (after successful CI):
- `2023_UTC_and_reporting_local_D_DF_days.csv`
- `2023_same_date_label_UTC_local_comparison.csv`
- `2023_pre_P95_control_quality_summary.csv`
- `scientific_admission.json`

Only once the true source CI succeeds can numerical results enter a **verified results** report. Original E2 manuscript Table 1 remains frozen to its original UTC day estimand; the local-day version must have its own release and source manifest.

## Next scientific gates

1. Source-verify complete local-day 2024 observed D independently of DF and calculate a transparent 2024 local-day P95 with a predeclared handling of incomplete edge days.
2. Requalify 2023 candidate local-day controls below the same coherent 2024 local-day P95 by BA.
3. Re-derive original 2024 extreme days and episode definitions under local-day bounds; never automatically migrate a frozen UTC episode ID to a different event-day.
4. Reaggregate ERA5 A/B/C hourly exposures onto the same local-day windows and preserve unapproved-BA-footprint flags.
5. Execute a separate local-day constrained Hungarian matching branch, report selection coverage and APE, then contrast against the original versioned UTC-day baseline.
