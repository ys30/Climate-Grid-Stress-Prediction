# C2 E2 — VERIFIED real local-day P95 and pre-ERA5 historical control cohorts (2026-12-03)

## Reproducibility and admission

Original source artifacts (SHA-pinned and replayed): 2023 EIA-930 `15294505301`, 2024 CISO `15291715914`, 2024 AZPS/BPAT `15292129405`.

**Successful [real workflow #47156451163](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47156451163)** with local-day/DST/P95 synthetic gate tests and three original source SHA verifications. Downloadable archived artifact `15753715033`: [original outputs](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47156451163/artifacts/15753715033). ZIP SHA-256: `f3136a9d192ffa26df9496934b236580ea7a9ad8b9b3a30c1f37ebc98781c213`, 75,179 bytes.

## Verified results (new local-day sensitivity cohort)

| BA | 2024 local days with complete positive actual D | Missing/invalid local dates | Nearest-rank local P95, MW | Individual high-P95 days | Persistent P95 episodes (length ≥2) | Persistent event local-days | Event days with complete D/DF | Qualified 2023 local-day controls BELOW 2024 local P95, before ERA5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CISO | 365 | 1 | 41,418 | 19 | 5 | 17 | 17 | 352 |
| AZPS | 365 | 1 | 7,798 | 19 | 4 | 13 | 13 | 340 |
| BPAT | 365 | 1 | 9,133 | 19 | 4 | 18 | 18 | 347 |
| **Total** | **1,095** | **3** | — | **57** | **13** | **48** | **48** | **1,039** |

The 2024 P95 is based on the **365 complete observed-demand local-day peaks**, with the one excluded local calendar day acknowledged. This is an **available-case threshold**, not a full 366-date threshold. A day qualifying as a high-P95 load event can exist without a valid DF; in this run, all 48 persistent candidate event local-days have complete paired D/DF to score the archive-record peak APE. A control must have all hourly positive D/DF paired observations, all hourly `0.5≤DF/D≤2`, and a local-day actual peak **strictly below** the corresponding 2024 BA-specific local-day P95. Local-day P95 is not artificially transplanted onto the original UTC day cohort.

**Comparison to original UTC baseline:** the original baseline contained 51 BA-event UTC-days and 14 original episodes (CISO 17/5, AZPS 16/5, BPAT 18/4). This **separately versioned** local-day result has 48 candidate local-days and 13 episodes (CISO 17/5, AZPS 13/4, BPAT 18/4). The two sets are defined by different daily intervals, thresholds and episode memberships; a count difference is not a causal effect or matched APE contrast.

## Science gates

- The BA timezone mappings are from PUDL secondary-source metadata; historical 2023/2024 independent BA-specific official confirmation is not completed.
- EIA archived D/DF are real historical series but original *first-issued* day-ahead forecast vintages are not certified.
- ERA5 A/B/C proxy geographical weights are not accepted as independently validated BA operational regions.
- **The 1,039 controls are pre-ERA5 candidates only.** No temperature-caliper or one-to-one assignment has been performed for this local-day cohort.
- The original nine matched UTC-day Table 1 contrasts and 51-day roster are unchanged.

## Data and code

Program: `scripts/c2_e2_real_local_day_p95_preweather_cohorts.py`. Tests: `tests/test_c2_e2_real_local_day_p95_preweather_cohorts.py`. Workflow: `.github/workflows/c2-e2-local-day-p95-preweather.yml`.

Artifact includes `2024_all_local_days.csv`, `2023_all_local_days.csv`, `2024_exploratory_local_P95_persistent_events.csv`, `2023_local_day_controls_below_2024_local_P95_before_ERA5.csv`, `local_day_P95_and_pre_weather_qualification_summary.csv`, and `scientific_admission.json`.

## ERA5 hourly reaggregation blocker

The original 59-archive A/B/C source reconstruction `scripts/c2_e2_reconcile_all_59_real_abc_archives.py` / `scripts/c2_e2_merge_full_era5_abc_batches.py` merges **408 UTC daily** BA-proxy mean-temperature rows (A/B/C); their source provenance records 24 observed hours but the merged tables are **daily aggregates**, not archived BA/proxy/hour temperature traces. The existing 408-date acquisition plan was built around the **original UTC-event / control** population, not the new 48-event/1,039-preweather-control local-day population. Neither the coverage nor the reconstructability of local-day interval means can be assumed.

A valid local-day reconstruction requires:
1. a new documented acquisition plan for every required **local calendar day** and its corresponding UTC hour-start intervals, including adjacent UTC dates and year-boundary hours;
2. source-original hourly ERA5 temperatures for candidate proxy A/B/C, reusing frozen spatial weight digests and rejecting any geometry changes;
3. each local day having precisely the expected 23/24/25 hourly intervals at the BA reporting zone, with no missing hour or imputation;
4. per-date and per-proxy SHA manifests, complete coverage of *both* the new 2024 event cohort and eligible 2023 controls, and no change in the original UTC baseline;
5. only then re-evaluate same weekday, nearby month, observed peak ±10% and ERA5 daily temperature ±2/4/6 °C constraints and one-to-one control competition.

A UTC **daily mean** cannot be converted to a BA-local daily mean by changing the date label. This is a material verification requirement, not an editorial task. No local-day A/B/C weather-matched APE is claimed in the current run.
