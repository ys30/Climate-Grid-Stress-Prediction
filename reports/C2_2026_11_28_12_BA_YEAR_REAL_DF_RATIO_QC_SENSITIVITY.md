# C2 E2 — 2023–2025 all 12 BA-years original-source ratio-quality sensitivity

**Date:** 2026-11-28 local / 2026-11-29 GitHub UTC. **Real EIA-930 historical D/DF** independently computed from four original, SHA-pinned GitHub Actions artifacts.

## Source evidence and CI caveat

- 2023: four BA successful **2023 job** in [run 46220439920](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46220439920); ZIP artifact **15294505301**, SHA-256 **`bbcb4f280ccbf9ff1ee59b8ede39ecf6d73ecb7bbde259cd3244a2a6bcbeaf03`**. The 2023 acquisition verified 69,692 raw source rows and 48 monthly EIA API totals, source CSV SHA **`15bd8ca29f566de359d960ee9f3e05d991da7664213c0ffd3e7c1fa179d0ed53`**; `integrity.json` passed and preserved two invalid negative AZPS D hours. Three BAs admitted >=350 complete positive hourly-paired UTC days. SRP 2023 **NOT ADMITTED (346 days)**. The combined two-year matrix is red because the *unnecessary repeated 2025 download failed*, not because the 2023 job failed; previously verified 2025 artifact is used below.
- 2024: CISO original success [run 46214863954](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46214863954), ZIP SHA `bd300b907d061bda863c5e2da0b24c653eae7e4de214a656f6aab71f81379d4b`; SRP/AZPS/BPAT original success [run 46217893153](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46217893153), ZIP SHA `e38e2a0ea98b30f7f4da755d13b8ffb4b5dc8754bad71e7197143457172bf0a5`.
- 2025: successful **2025 job** in [run 46220056737](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46220056737), ZIP artifact **15292944067**, SHA-256 **`eb2c2515b9e2029c140759979f055f002c25a7abe33ec911a165adc46fd38822`**, 48 BA-month source totals reconciled.

## Exactly reproducible quality rule

1. Preserve all original EIA hourly-ending `period,respondent,type,value` source rows with original artifact SHA and input CSV SHA. Convert to interval-start UTC via `period - 1 hour`.
2. Primary *positive complete-pair* daily cohort requires **all 24 UTC hours with finite D > 0 and DF > 0**; calculate signed **difference of daily maxima** `max(DF)-max(D)`, in MW.
3. Secondary *gross ratio quality* sensitivity: for each primary complete day, flag every hour with `DF/D < 0.5` or `DF/D > 2`. **Exclude that entire calendar day** (not just the anomalous hour) from the secondary mean, without modifying official source or replacing values.
4. The original ***minimum 350 complete days per BA/year*** admission threshold is applied **separately** to both primary and secondary cohorts. Source integrity passing does not override insufficient quality days. The ratio flag is a transparent robustness criterion, **not proof** of an invalid observation nor universal recommended EIA cleaning rule.

### All 12 authentic BA × year results

| Year | BA | Primary positive 24h days | Ratio-flagged days / hours | Ratio-clean days | Primary MAE MW | Ratio-clean MAE MW | Ratio-clean >=350-day gate |
|---:|---|---:|---:|---:|---:|---:|---|
| 2023 | CISO | 363 | 0 / 0 | 363 | 619.45 | 619.45 | **pass** |
| 2023 | SRP | **346** | **11 / 12** | **335** | **1,263.77** | **119.19** | **fail** |
| 2023 | AZPS | 363 | 5 / 5 | 358 | 153.50 | 107.77 | **pass** |
| 2023 | BPAT | 362 | 0 / 0 | 362 | 136.76 | 136.76 | **pass** |
| 2024 | CISO | 363 | 0 / 0 | 363 | 690.10 | 690.10 | **pass** |
| 2024 | SRP | 360 | 0 / 0 | 360 | 160.86 | 160.86 | **pass** |
| 2024 | AZPS | 366 | **4 / 8** | 362 | 156.35 | 104.15 | **pass** |
| 2024 | BPAT | 366 | 0 / 0 | 366 | 143.72 | 143.72 | **pass** |
| 2025 | CISO | 361 | 1 / 1 | 360 | 678.40 | 679.58 | **pass** |
| 2025 | SRP | 361 | 1 / 1 | 360 | 185.98 | 185.85 | **pass** |
| 2025 | AZPS | 352 | 1 / 2 | 351 | 295.03 | 277.82 | **pass** |
| 2025 | BPAT | 365 | 0 / 0 | 365 | 140.84 | 140.84 | **pass** |

2023 SRP is a **data quality diagnostic only**: its primary MAE is contaminated by extreme D values up to roughly 70,000 MW alongside DF around 3,000–5,000 MW, and primary/ratio-clean cohorts both fail the 350-day gate. Do **not** cite either 1,263.77 MW or 119.19 MW as an admitted annual performance estimate.

The larger scientific conclusion is **heterogeneous forecast-error data quality**, not universal worsening under persistent load: ratio-clean AZPS 2024 MAE falls from 156.35 to 104.15 MW while BPAT is unchanged all three years. These differences are selection effects from removing entire days; they do not establish a particular mechanism.

## Independent execution and next gate

The archived reproducibility bundle for this report contains **all four original real-data ZIPs**, an independently executed pure-standard-library Python `independent_ratio_audit.py`, `ratio_sensitivity_by_ba_year.csv`, `ratio_flagged_hours.csv`, `archive_sources.csv` and machine-readable SHA/result summary. The script validates **ZIP artifact SHA, CSV hash, input row count, BA, UTC hour-ending, duplicates, full positive paired days and all 12 annual outcomes**. The artifact source from the previously successful 2025 job is intentionally reused, not redownloaded simply to make the new joint matrix green.

**Remaining limitations:** gross-ratio flags require official source/BA review; original DF issuance vintage is not independently attested; standardization by magnitude, season/weather matching and episode-level dependence remain essential; 2023→2024 historical P95 training/evaluation thresholds require a predeclared missing-day treatment and independent source completion.
