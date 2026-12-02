# C2 E2 — Source-pinned real 2024 EIA-930 UTC vs reporting-local operating-day diagnostic

**Analysis status:** New actual-source workflow prepared; numeric findings require the workflow to finish successfully. Not a change to original Table 1 or the 51 frozen event-day cohort.

## Authoritative date semantics and documented BA reporting-zone metadata

The [EIA Hourly Electric Grid Monitor documentation](https://www.eia.gov/electricity/930-content/about.html) states that records use **hour-ending** conventions, local BA reporting times and possible 23-/25-hour reporting days during daylight-saving changes. EIA also notes historical revisions to reported data. A published historical API series does not certify its **first-issued** forecasts.

The [PUDL EIA-930 documentation](https://docs.catalyst.coop/pudl/en/v2026.2.0/data_sources/eia930.html) explains that UTC and local source timestamps coexist, that timezone geography can be unexpected, and that BA reporting zones are stored in the balancing-authority metadata table. The [PUDL 2025.12.1 code metadata](https://docs.catalyst.coop/pudl/en/v2025.12.1/data_dictionaries/codes_and_labels.html) identifies:

| BA | Secondary-source report timezone |
|---|---|
| CISO | `America/Los_Angeles` |
| AZPS | `America/Phoenix` |
| BPAT | `America/Los_Angeles` |

These are PUDL reporting metadata, **not inferred from geography**. Their applicability to every hour of the 2024 source study has not been independently validated against authoritative 2024 change records. The real-data workflow preserves this limitation as an explicit scientific admission flag.

## Critical corrected hour-ending rule

For each UTC hour-ending instant `t_end`, define the interval `[t_end−1h, t_end)`. Assign it to an operating day based on `(t_end−30min)` in the BA reporting zone. **Do not use `t_end.astimezone(zone).date()` without accounting for the instant at local midnight**: the hour ending 00:00 on July 1 belongs to the June 30 operating day (last hour). Convert the UTC interval midpoint to the local zone before extracting local date/weekday/month. This also disambiguates repeated local clock times at autumn DST fallback.

The same rule applies when comparing an ERA5 hourly *interval-start* timestamp `t_start`: use the midpoint `t_start+30min`. EIA D/DF hour-ending and ERA5 interval-start values can then be aligned by a common physical time interval, with the same operating-day definition.

The synthetic regression workflow [run 46984276519](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46984276519) passed the updated midnight and DST date contracts. The previous [run 46984250528](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46984250528) failed before the corresponding test timestamps were corrected; the corrected successful run is the relevant validation.

## Source-locked real-data design

Original 2024 EIA D/DF API hourly artifacts, **not newly retrieved or edited values**:

- CISO: original GitHub Actions archive ID `15291715914`; source hash pinned in `scripts/c2_e2_e1_era5_to_real_df_source_bridge.py`.
- AZPS/BPAT: original archive ID `15292129405`; source hash pinned in the same bridge.
- Both archives include `source/eia930_D_DF_hourly.csv` (original API `period,respondent,type,value` schema). The new script checks ZIP hashes via the existing pinned source-opening function, requires one unique BA/hour/type, and does not fabricate missing D/DF.
- Source code: `scripts/c2_e2_real_2024_reporting_day_sensitivity.py`.
- Workflow: `.github/workflows/c2-e2-real-2024-reporting-day.yml`.
- Tests: `tests/test_c2_e2_real_2024_reporting_day_sensitivity.py`.

For all 366 calendar labels in leap year 2024 for each of the three BAs, compare (a) 24-hour **UTC interval-start day** and (b) 23/24/25-hour **reporting-local operating day**. Check hourly completeness and positive D/DF pairs. Report counts of complete days in each scheme, dates complete in both, numbers of dates where the same date label has a changed actual-load peak, and numbers of UTC hourly observation intervals whose BA-local date/weekday/month differs.

The *same date label* comparison is a **window-definition sensitivity**, not an alignment of the same event or physically identical 24-hour window. It should not be used to claim the event outcome changed in the underlying hour.

## Admission / publication restrictions

1. The 2024 real hourly analysis provides a calendar boundary **diagnostic** only. It does **not** recreate the 2023 historical control pool under local-day eligibility.
2. The source-locked 2024 event cohort originally uses a UTC-day P95 and weather criterion. A local-day reconstruction requires a new **versioned event-selection decision**, 2023 local-day controls, and ERA5 local-day resampling before the original matching main table can be compared fairly.
3. The original 51 event days, 14 original episode identifiers, and nine Table 1 APE estimates remain **unchanged and identified as UTC-day results**.
4. The PUDL IANA reporting-zone mapping is evidence-supported but historical 2024 official BA metadata confirmation remains open. Historical first-issued DF forecast vintages also remain unverified.
5. Candidate ERA5 A/B/C weather geographies remain unapproved as actual BA territorial exposures.
6. No climate causation, prospective forecasting skill, or correction of match-selection bias is claimed.

**Workflow results must not be filled in from assumptions or synthetic tests.** Once the source-locked real workflow completes, preserve its exact summary and artifact digest in a follow-on verified-results report.
