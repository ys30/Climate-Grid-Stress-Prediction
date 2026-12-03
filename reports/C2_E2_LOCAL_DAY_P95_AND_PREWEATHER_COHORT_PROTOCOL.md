# C2 E2 — Separately versioned 2024 BA-local observed-D P95 and 2023 preweather controls

**Status:** source-verified execution requested; numerical results may be quoted only after successful original source CI. This is an exploratory BA-local calendar-day *sensitivity cohort*, not a replacement for the original UTC-2024 51-event, 14-episode baseline or Table 1.

## Why a different P95 is required

The original E2 observed-peak daily event selection was frozen on UTC days. Source-pinned 2023 and 2024 hourly reruns proved that grouping the same physical EIA hourly observations under a candidate BA-local reporting calendar changes daily peak values and the day-eligible comparator pool. The exact local-day event selection must therefore use **local-day observed D P95**, not the older UTC-day P95.

**Sample admission policy:** For each BA, consider only 2024 local calendar dates with exactly 23, 24 or 25 expected hour-ending intervals (DST as appropriate) and **complete positive actual D**. The new P95 is the nearest-rank 95th percentile of the observed daily peak MW across these eligible dates. If the eligible set is fewer than 300 dates, fail rather than silently compute a severely degraded sample threshold. Any omitted day, including the source-year boundary, is excluded and counted in the summary. This P95 is an *empirical available-case threshold*, NOT an estimate of the full 366-day local-day P95 when any dates are missing.

**Event-day construction:** Select dates with observed peak `>=` the BA local-day P95; chain adjacent local calendar dates; retain chains of length `>=2` days. These are *new* local-day event episodes, with their own IDs. The original CISO source-frozen UTC episode registry is NOT projected into this new calendar. If archived DF is incomplete on an observed-D-valid event day, retain the event as an observed-demand event but **do not invent APE** for it.

**Historical control screening:** Replay SHA-pinned original 2023 EIA D and DF hourly records. Each local-day control must have 23/24/25 complete *positive paired* D/DF observations and `0.5 <= DF/D <= 2.0` at **every** hour. Additionally require `2023 local-day observed peak < 2024 BA-specific local-day P95`. Store the candidate control list and full qualification waterfall.

**Do not call the resulting controls 'final matched controls.'** ERA5 A/B/C proxy temperatures must be reaggregated to the same local-day boundaries and then the weekday/month/peak-temperature constrained one-to-one historical matcher must be rerun. The new cohort uses PUDL secondary-source BA reporting zones; full historical official BA zone mapping remains a publication gate.

## Exact pinned inputs

2023 original archival artifact `15294505301` with ZIP SHA `bbcb4f280ccbf9ff1ee59b8ede39ecf6d73ecb7bbde259cd3244a2a6bcbeaf03`. Original 2024 archives `15291715914` (CISO) and `15292129405` (AZPS/BPAT), with source SHA values checked against existing first-party source-bridge implementation. Original EIA-930 hourly values, source `period,respondent,type,value`, remain unmodified and are not simulated.

- Code: `scripts/c2_e2_real_local_day_p95_preweather_cohorts.py`
- Synthetic regressions: `tests/test_c2_e2_real_local_day_p95_preweather_cohorts.py`
- Real archive workflow: `.github/workflows/c2-e2-local-day-p95-preweather.yml`
- Execution: [GitHub Actions workflow #47156451163](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47156451163)

## Numerical output manifest

On successful run the artifact contains:

- `2024_all_local_days.csv` — full local-day observed-D and D/DF eligibility for all 2024 BA calendar date labels;
- `2023_all_local_days.csv` — full candidate local-day history for 2023;
- `2024_exploratory_local_P95_persistent_events.csv` — newly defined 2024 P95 persistent events, **not original 51 events**;
- `2023_local_day_controls_below_2024_local_P95_before_ERA5.csv` — non-weather-qualified candidate historical controls;
- `local_day_P95_and_pre_weather_qualification_summary.csv` — each BA's observed-D-day count, missing counts, threshold, high days, persistent episodes, scored event days and historical controls;
- `scientific_admission.json` — explicit missing source, geometry, vintage and independent timezone verification flags.

**No verified local P95 numbers are asserted in this protocol.** The workflow must pass, the real original sources must match their frozen digests, and the results must be read directly from the CI logs or artifacts before entering any manuscript claim.

## Non-negotiable scientific caveats

- PUDL zone codes are a secondary source for CISO/AZPS/BPAT, not fully independently validated historical 2023/2024 BA source-reporting zone logs.
- Requiring paired D/DF for the *outcome* is distinct from complete observed D for a *weather-related load event*. Both statuses are retained.
- This study uses archived EIA DF values; original forecast issuance-time vintage is not verified.
- ERA5 A/B/C geographical proxies are not approved BA operational geographies; weather matching is not yet performed here.
- No retrospective contrast can be called prospective load forecasting skill or anthropogenic climate-change attribution.
- The new available-case local-day P95 threshold is not silently comparable to the original 366-day UTC CISO episode registry threshold; results must be explicitly versioned.
