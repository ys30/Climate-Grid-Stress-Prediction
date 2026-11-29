# C2 E2 — 2024 verified original E1 ERA5 geography-proxy vs official EIA D/DF source-vintage bridge

**Executed 2026-11-29, US Mountain.** A real hourly-source audit, not a weather/forecast causal model.

## Previously independently verified original data archives

- **E1 actual 2020–2025 ERA5 × EIA-930 hourly:** [Actions run 43629200989](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/43629200989), ZIP SHA `bc226839dbd4ababedfe2b4079cb79f06c3b0dd9d9971f3c98b3d27256eaa504`; inner hourly gzip SHA `88551b144acfaafb1be1e1a4691cd263101241a3b6def4429c3f099a006419ac`. The E1 2-m temperature is a **genuine ERA5 gridded reanalysis candidate-area proxy**, not a weather station observation nor validated BA electricity load exposure. The historical 2018 source BA polygon geometry remains **unapproved**.
- **CISO official EIA API 2024 D/DF:** [Actions run 46214863954](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46214863954), ZIP SHA `bd300b907d061bda863c5e2da0b24c653eae7e4de214a656f6aab71f81379d4b`.
- **SRP/AZPS/BPAT official EIA API 2024 D/DF:** [Actions run 46217893153](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46217893153), ZIP SHA `e38e2a0ea98b30f7f4da755d13b8ffb4b5dc8754bad71e7197143457172bf0a5`.

All three ZIP SHA-256 values and E1 hourly gzip member SHA were independently verified against actual downloaded bytes **before** analysis; no source rows edited. Source EIA `period` is UTC hour-ending; E2/API rows were moved **one hour back** to align with E1 ERA5 UTC interval-start. E1 candidate hourly ERA5 2024 temperature is aggregated into UTC day **only if all 24 hours are present**; the E2 official *API* actual D and forecast DF remain the only inputs to E2 operator forecast scoring. No missing D/DF hour imputed and no silent E1-vs-API data overwrites.

## Actual independently recomputed cross-vintage results

| BA | 2024 E1 candidate ERA5 hours | Both E1 and API observed-D hours present | E1 vs API observed-D differing hours | API complete observed-D days | API full 24h D+DF days with ERA5 proxy |
|---|---:|---:|---:|---:|---:|
| CISO | 8,784 | 8,736 | **0** | 366 | **363** |
| AZPS | 8,784 | 8,784 | **0** | 366 | **366** |
| BPAT | 8,784 | 8,784 | **56** | 366 | **366** |
| SRP | 8,784 | 8,736 | **1** | 362 | **360** |
| **Total** | **35,136** | **35,040** | **57** | **1,460** | **1,455** |

**BPAT** differences are spread over **25 UTC dates**, concentrated 2024 Aug 6–Oct 3; first examples: 2024-08-06 15:00 UTC E1 6,629 MW vs API 6,630 MW; Aug 7 07:00 UTC E1 5,934 MW vs API 5,932 MW. **SRP** difference is 2024-07-14 11:00 UTC E1 4,839 MW versus API 4,838 MW. E1's missing CISO actual D hours explain **8,736 E1 D versus 8,784 API D**, but the API original D is complete across 2024. Both original E1 and API actual D have 8,736 shared D rows for SRP; the 48 missing hours remain missing in API, so SRP is not eligible for full-year observed-D threshold classification.

**Scientific implication:** E1 archive vintage and E2 current API original D are **not byte-identical across BAs**. E2 official API D/DF remains the scoring source; E1 only contributes a candidate meteorological covariate with explicit spatial provenance. Do not claim the 57 differences represent errors or weather impacts; independently investigate historical source revision and whether BPAT differences affect maxima on individual event dates.

## Reproducibility and CI

- Repository source code added: [`scripts/c2_e2_e1_era5_to_real_df_source_bridge.py`](../scripts/c2_e2_e1_era5_to_real_df_source_bridge.py).
- New GitHub Actions workflow [`c2-e2-2024-era5-df-source-bridge.yml`](../.github/workflows/c2-e2-2024-era5-df-source-bridge.yml) downloads the three **original artifact ZIP bytes**, enforces exact source archive hashes, rechecks 2024 BA-hour reconciliation, and uploads the two diagnostic outputs, with **no new ERA5 or EIA network data retrieval**. The workflow [run 46236878162](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46236878162) was **queued at the time of report creation**, so do not call it CI-verified until completed.
- Independently executed full source local Python audit emitted `daily_weather_vs_d_df_2024.csv` (all 1,464 BA-day rows) and `bridge_integrity_summary.json`. Original three ZIPs and this executed script+results are bundled in `C2_E2_2024_Real_ERA5_DF_Vintage_Bridge.zip`, ZIP SHA-256 `299bb7a6eaec183644074320fb4575170024a3f6bc0e127702b264e5e2e86304`.

## Admission boundaries before using weather adjustments

1. **Geography gate not passed:** original E1 2018-vintage inferred BA polygons are not approved for 2024 historical grid operations. AZPS and SRP candidate masks overlap substantially, and area average is not measured BA electricity load-weighted thermal exposure.
2. **DF issue-time vintage not certified:** E2 EIA historical reported day-ahead forecast may not be the immutable original issuance. Future forecasting claims require original operational vintage evidence.
3. **No D-vintage substitution:** always score against the pinned E2 API D/DF pair and retain E1/API D differences as a secondary source-vintage diagnostic.
4. **No causal interpretation:** daily matching of temperature proxy to demand episodes does not establish climate warming impact, causality of extreme events, or PyPSA resource adequacy effects.
5. **Next useful analysis:** on this joined day table, audit the candidate ERA5 temperature distributions of original 2024 persistent events versus historical candidate controls with a predeclared weather caliper and 2023 historical ERA5 daily proxy, keeping geographic admission fail-closed. Prioritize independent BA GIS crosswalk and source-vintage review before model fitting.
