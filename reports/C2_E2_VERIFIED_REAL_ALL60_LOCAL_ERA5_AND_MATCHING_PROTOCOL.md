# C2 E2 — Complete genuine BA-local ERA5 A/B/C and separately versioned historical APE matching

**Verified real-source milestone (2026-12-04):** [GitHub Actions #47459378981](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47459378981) fully succeeded, including **all original source download, independent SHA and exact-hour key auditing, and local-day ERA5 A/B/C reaggregation**. This is not merely a green workflow with skipped steps: full audit and local exposure aggregation were both marked success.

## Independently verified observed results

- **60/60 original real ARCO ERA5 source batches**, each independently checked against the original frozen source plan and candidate A/B/C spatial weight SHA-256.
- **416 distinct source UTC calendar days**.
- **119,808 actual archived four-BA × ABC × UTC-hourly source records**, including the fourth source BA SRP.
- **78,264 / 78,264 required CISO/AZPS/BPAT × proxy × source-hour keys present (100%)**, no imputation.
- **11,592** valid extra original three-BA × proxy hourly source records outside requested local-day windows, counted and not used; **29,952** SRP × proxy original source records independently source-audited but omitted from three-BA matching.
- **1,087 complete BA-local calendar days**, exactly **48 original-source-derived 2024 persistent candidate load event BA-days** and **1,039 original-source-derived 2023 past-only candidate controls**.
- **3,261 complete genuine ERA5 A/B/C daily exposure rows** (1,087 BA-local-days × three candidate proxy masks), correctly reconstructed from 23-, 24- or 25-hour local reporting days.
- Complete output artifact ID **15905987858**, ZIP SHA-256 `91f1e79e29952cba0b8212b1e723c35773959b3afd9e4594d0d00b071bc36b6b`: [download real source-audited data](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47459378981/artifacts/15905987858).

All numbers above were read from the **successfully executed original full-run job log**, not inferred from scheduled batches. Previous real-source cohort reconstruction and nearest-rank 2024 local-day P95 calculations used genuine EIA-930 D/DF source ZIPs, run [#47156451163](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47156451163): CISO local P95 41,418 MW (5 episodes, 17 event days, 352 pre-weather controls); AZPS 7,798 MW (4 episodes, 13 event days, 340 controls); BPAT 9,133 MW (4 episodes, 18 event days, 347 controls).

## New matched study initiated

- Code `scripts/c2_e2_real_local_day_abc_matched_ape.py`.
- Synthetic behavioral tests `tests/test_c2_e2_real_local_day_abc_matched_ape.py`.
- Real data CI [#47464670127](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47464670127), workflow `.github/workflows/c2-e2-real-local-day-abc-matched-ape.yml`. **Queued at this report checkpoint; no observed local matched APE values yet.**
- The workflow downloads source-verified *original* EIA 2024 local events, 2023 source-qualified pre-weather controls and source SHA-verified 2023/2024 BA-local ERA5 A/B/C daily temperatures. It fails closed on cohort counts, episode labels, unique BA/date, positive demand, numeric nonnegative archived EIA DF APE and exact full 78,264 source hour + 3,261 daily exposure provenance.
- Retrospective one-to-one Hungarian matching invokes the **same original E2 matching method**, requiring same weekday, BA, 2023-only history, event-vs-control peak relative difference ±10%, same month or adjacent month, and candidate real ERA5 BA-local mean temperature difference no greater than 2°C, 4°C or 6°C.
- All three original candidate proxy geometries A/B/C are rerun separately over the **same source-qualified BA-local event/control cohort**, yielding 3 BAs × 3 proxies × 2 month-window choices × 3 temperature calipers = **54 sensitivity cells**.
- Outputs, if CI passes: source-pinned per-pair event minus control archived EIA DF APE in percentage points; matched count, no-candidate and unique-control competition counts; common matched event set across A/B/C and changed matched controls; and explicit non-approval manifest.
- Every historical control can be selected **only once per BA/proxy/window/caliper matching problem**. Event-level APE estimates remain **selected-pair descriptive retrospective comparisons**, not causal climate attribution, forecast accuracy improvement, a prospective error estimate or independently verified first-issued DF forecasts.

## Essential comparison safeguards

The original **51 UTC event BA-days / 14 UTC episodes** and nine source-frozen matched APE results **remain untouched**. The separately versioned local 48-event / 13-episode sample is not identical; differences in matched APE can reflect cohort membership, date boundary convention, nearest-rank P95, historical control selection and A/B/C geographic weighting. Avoid interpreting cross-definition means as a clean temporal-boundary causal effect. Do not infer significance from unclustered event-days. Report episode equal-weighted contrasts and leave-one-episode-out checks after actual local matched numeric results have been verified.

## Remaining journal admission gates

Historical reporting-zone authority for each BA/year (currently PUDL secondary metadata), independent official BA footprint confirmation of A/B/C proxy geography and **original day-ahead forecast issuance-time vintage** remain unverified. These caveats restrict the exercise to exploratory retrospective archived error matching even though source hourly ERA5 completeness is now verified.
