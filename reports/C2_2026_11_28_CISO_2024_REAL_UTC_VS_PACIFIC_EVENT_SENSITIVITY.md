# C2 — CISO 2024 authentic EIA demand: UTC vs Pacific civil-day persistence sensitivity

**Audit date:** 2026-11-28. **Evidence type:** actual observed EIA-930 demand `D` only; **not** day-ahead forecast `DF`.

## Provenance and executed audit

Recovered EIA API source data from successful [GitHub Actions run 44427373589](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/44427373589), artifact **14486655626**. Original artifact ZIP SHA-256: `41b32b4fd15c31310871b304d455276a18468138d4458928a2910bb1929fdf9a`. The validated derived 2024 CISO UTC-interval-start CSV SHA-256: `375403e3fd278280bf8eb4140661f6dc7ab9102fa7111f2489a05c44f3051d9c`.

Independent Python execution verified exactly **8,784 unique, continuous UTC hours**, `hour-ending == interval-start + one hour`, all MW values parse as finite/nonnegative, and **366 complete UTC dates**. Conversion to `America/Los_Angeles` observes real Pacific DST transitions. Source covers 2024 UTC; the Pacific calendar dates **2023-12-31** (8 observed hours / 24 needed) and **2024-12-31** (16/24) were excluded for incomplete local-day boundaries. This leaves **365 complete Pacific days**, including **2024-03-10 (23 hours)** and **2024-11-03 (25 hours)**. To isolate day-boundary effects from calendar-sample effects, a *common-date 365-day UTC comparison* was also computed.

## Results from real data

For each calendar, compute daily maximum `D`, the in-sample nearest-rank q-th percentile, mark days with peak >= threshold, then count consecutive calendar-date runs of length >=2.

| Calendar | Complete days | P90 threshold (MW) / events / days | P95 threshold / events / days | P97.5 threshold / events / days | P99 threshold / events / days |
|---|---:|---|---|---|---|
| UTC full 2024 | 366 | 39,279 / 9 / 35 | 41,418 / 5 / 17 | 43,417 / 4 / 10 | 45,112 / 1 / 3 |
| UTC same-date subset | 365 | 39,279 / 9 / 35 | 41,418 / 5 / 17 | 43,417 / 4 / 10 | 45,112 / 1 / 3 |
| Pacific complete civil dates | 365 | 39,249 / 9 / 33 | 41,418 / 5 / 17 | 43,106 / 3 / 8 | 44,727 / 1 / 2 |

**350 of the 365 same-label daily peaks differ** between UTC and Pacific calendars. This is expected: the time window used to define each day is different. It is **not** evidence of EIA measurement errors.

At P95, a 7-day continuous September extreme appears as **Sept 4–10 UTC** but **Sept 3–9 Pacific**, with both calendars reporting 5 persistent events comprising 17 days. At P97.5, UTC reports **4 persistent events / 10 event days**, versus Pacific **3 / 8**; at P99 the UTC longest event is **3 days**, versus Pacific **2 days**.

## Research implications and hard boundaries

- **Lock a calendar/clock convention before event comparisons.** For the current C2 historical test pipeline, retaining UTC interval-start days is most consistent with the normalized EIA-930/ERA5 design. Add an explicitly labelled Pacific-local-day sensitivity, not a mixed-calendar merge.
- A BA-dependent local-day policy can be useful operationally but must be coupled to the relevant BA's local timezone and proper daylight-saving rules. Do not reuse Pacific offsets for AZPS, SRP or BPAT without careful BA/timezone geography decisions.
- The P90–P99 percentile thresholds here use **2024 outcomes** and are descriptive, **not** the frozen train-year high-load thresholds for prediction evaluation.
- This artifact contains **D, not DF**: there is no basis here for estimating operator day-ahead MAE, forecast signed bias, or original forecast vintage. No weather hindcasts or future CMIP6/PyPSA projections were included.
- This does not validate prior SRP 142-day persistent-event results, and the same-date daily-peak differences **must not** be interpreted as differences in energy delivered.

## Reproducibility

The self-contained ChatGPT analysis archive `C2_CISO_2024_Timezone_Event_Sensitivity_2026-11-28.zip` includes original Actions artifact, executed Python script `local_day_sensitivity.py`, five passing `unittest` cases and raw tabulations:

- `timezone_threshold_summary.csv`
- `timezone_persistent_events.csv`
- `timezone_daily_peak_comparison.csv`
- `timezone_audit.json`
- `test_log.txt`

Archive SHA-256 **`afac787aa63a618040b01f837707a966efd3cb1acfe1a773268356aa093f2fa1`**, ZIP CRC verified. All five tests passed locally using the authentic 2024 source; this does **not** assert the latest GitHub CI has passed.
