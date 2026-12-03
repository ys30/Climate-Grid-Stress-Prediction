# C2 E2 — Local-day ERA5 A/B/C exact-hour acquisition plan and validation gate

## Inputs

The source-locked exploratory local-day **48 event BA-days / 1,039 pre-weather historical controls** were verified in real workflow [#47156451163](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47156451163), artifact `15753715033` (ZIP SHA-256 `f3136a9d192ffa26df9496934b236580ea7a9ad8b9b3a30c1f37ebc98781c213`). The original UTC daily A/B/C ERA5 analysis used the [59 archive reconstructed 408-date data](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46560989145) and does not by itself provide BA-local hourly exposure aggregates.

## New plan implementation

- `scripts/c2_e2_local_day_era5_hourly_acquisition_plan.py`
- `tests/test_c2_e2_local_day_era5_hourly_acquisition_plan.py`
- `.github/workflows/c2-e2-local-day-era5-hourly-plan.yml`

The plan **requires exact original CSV membership** (48 2024 event BA-days: 17 CISO, 13 AZPS, 18 BPAT; 1,039 2023 preweather control BA-days: 352 CISO, 340 AZPS, 347 BPAT). It fails if the counts, years, duplicate dates or BAs differ. Each source local day is converted to the actual sequence of UTC hourly **ERA5 interval-start timestamps**, from local midnight to the next midnight, using historical IANA-zone conversion. The expected count may be 23/24/25 across DST, and the interval midpoints are checked to still belong to the selected local calendar day. Cross-UTC-date windows and year-boundary hours are retained as requirements.

The outputs are an exhaustive list of the 1,087 required BA-local-day exposure windows, a deduplicated set of UTC source dates to retrieve, and a manifest of per-BA unique source-hour counts and grouped UTC date batches. **Source data are not retrieved by the planning program**; no missing weather data are filled or artificially generated.

The new plan is separate from the old 408-date UTC-day A/B/C source plan and retains the original UTC matched-event result intact.

## Next runnable workflow after plan validation

1. Download and verify the original A/B/C spatial weight CSVs and source weight SHA fingerprints from the earlier real-source pilot (see `scripts/c2_e2_real_abc_source_batch.py`); do not change weights between old and new experiments.
2. Query genuine ARCO ERA5 2-m hourly temperature from the existing original weather source only for the exact timestamps required by the new plan, with checkable source grid counts and retrieval provenance.
3. Preserve **hourly** BA×A/B/C temperature rows and individual UTC interval-start timestamps in new archival artifacts; the previous batch script collapsed each day to a UTC mean and so is not reusable for local reaggregation by itself.
4. Require a strict bijection between each needed local BA×proxy×interval and an observed source ERA5 hour. Check 23/24/25 expected count, source geometry hash and daily output digest. No interpolation, hourly imputation, synthetic weather or date relabeling.
5. Match only after every new event and candidate control has complete ERA5 A/B/C local-day exposures. Reapply original one-to-one assignment, weekday, month, ±10% peak and temperature calipers. Report any lost weather coverage explicitly.
6. Release a **separate** local-day matched APE table and direct original UTC versus new local-day design comparison, preserving the original 51/14 main table. Explicitly note that different event membership, temporal windows and historical controls change the estimand.

## Outstanding scientific admission gates

- BA reporting zones are based on secondary PUDL metadata, with 2023/2024 historical BA-specific authoritative verification still needed.
- A/B/C geographic masks are unapproved representations of actual BA footprints.
- Archived EIA D/DF values have no verified original issue-time snapshots; no prospective forecasting skill claims.
- Exact hour acquisition plan is not itself an ERA5 source retrieval, validated match or peer-reviewed inference.

See `reports/C2_E2_VERIFIED_LOCAL_DAY_P95_PREWEATHER_RESULTS.md` for verified current numeric results. No ERA5-local weather-matched numeric results are yet asserted.
