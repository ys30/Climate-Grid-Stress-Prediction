# C2 E2 — Real ARCO ERA5 hourly A/B/C first-source-day pilot

**Status:** true source extraction workflow submitted; outcome pending GitHub Actions completion. This is an incremental data-availability pilot, NOT full local-day weather reconstruction or matched APE.

## Verified background and dependency

The new E2 BA-local-day preweather analysis [run #47156451163](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47156451163) produced 48 persistent 2024 load event local days and 1,039 candidate 2023 historical control local days. Their exact 23/24/25-hour ERA5 temperature exposure intervals must be rebuilt using actual hourly ARCO ERA5 data rather than re-labeling old UTC daily means.

The exact-hour source plan has its own [GitHub run #47160136101](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47160136101). Its artifact is a dependency of the new real hourly pilot; if that plan run fails or has not finished, the pilot must not substitute a guessed source date.

## This pilot

- Script: `scripts/c2_e2_local_day_era5_real_hourly_pilot.py`
- Workflow: `.github/workflows/c2-e2-local-era5-hourly-pilot.yml`
- [Real hourly pilot run #47164090549](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47164090549).
- The script reads the real local-source plan and uses the **first required UTC source date only**; this intentionally limits cost/IO, and makes **no coverage claim for the 1,087 local-day exposures**.
- Recovers the original SHA-pinned 3 spatial-weight artifacts (A `14095761221`, B `14136921978`, C `14142580281`) and C population-weight provenance manifest. It uses `assert_weights()` from the original real A/B/C pilot, rejecting any weight fingerprint change.
- Reuses public ARCO ERA5 `STORE`, `xarray.open_zarr`, and the original `calculate_24` evaluator. The original calculation retrieves genuine bounded spatial source grids.
- Strictly verifies the **288 source rows = 24 UTC hours × 4 BAs × 3 candidate spatial proxies**, requires unique BA/proxy/hour timestamps, valid observed temperatures and no geography approval. The small pilot preserves **all original hourly temperatures** rather than collapsing them into one UTC daily mean.
- Output: `first_original_UTC_day_REAL_ERA5_ABC_HOURLY_UNAPPROVED.csv`, SHA-pinned by `source_hourly_pilot_manifest.json`.
- GitHub Actions uploads the pilot output as `c2-e2-REAL-ERA5-ABC-FIRST-UTC-DAY-HOURLY-ONLY-NO-LOCAL-MATCH`.

## Admission gate and next phase

The pilot is successful **only if** the original plan is available, genuine ERA5 source access works, weight hashes pass and all observed 288 source rows validate. Even successful pilot output is *not* evidence of complete local-day weather coverage: the reference sample requires many additional hour-start intervals across 2023/2024 BA local-day windows. The exact-hour plan's observed required source dates and counts must be read from its successful logs before expanding batches.

After a successful pilot, implement chunked fetching of all required UTC source dates under the same immutable plan with per-date/hour SHA checks, source temperature bounds, full BA×A/B/C coverage and 23/24/25-hour local aggregation. Only after source-complete exposure verification should we rerun the original constrained one-to-one Hungarian matcher on this **different local-day** event/control cohort.

As before: archived EIA DF first-issued vintage unverified; PUDL-sourced reporting-zone historical applicability unverified; A/B/C candidate BA geographies unapproved; old UTC-day main Table 1 unchanged.
