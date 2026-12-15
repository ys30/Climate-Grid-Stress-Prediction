# C2 E3 B2 — Actual BPA 2023 official operational BA source: UTC continuity audit (2026-12-15)

**Result**: [GitHub Actions #49596809410](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/49596809410) **SUCCESS**. This is independent *operator-published* BPAT/Bonneville BA load series **source readiness**, not a geospatial boundary or EIA-930 equivalence certification.

## Original source, preserved byte-exact

BPA Transmission Technical Operations official historical site: https://transmission.bpa.gov/business/operations/wind/ . It publishes 5-minute BPA BA load/generation/interchange for years 2007-present. For 2022 onward the site notes a change in data format on 2022-08-17.

The 2023 source used was:
`https://transmission.bpa.gov/business/operations/wind/OPITabularReports/WindGenTotalLoadYTD_2023.xlsx`.

Original workbook SHA256: `f24f2bfa3cf6e778e6bc3455c6139ffec687b5f8d6dd4b374c0c4c10cbddfb30`.
Original bytes: 10,980,901. Workbook worksheets `Data` and `Details`. `Data` contains 105,122 total Excel rows (two header/title rows plus 105,120 source observations), 17 columns. Original file, header/schema JSON, full timestamp-continuity QA JSON archived as run artifacts.

Headers include explicitly named `Date/Time (UTC)`, `TOTAL BPA CONTROL AREA LOAD (MW; SCADA 45583)`, `NET INTERCHANGE (MW; SCADA 45581)`, hydro, thermal, nuclear, wind and solar measures. All are BPA operator records, not automatically equivalent to EIA-930 D series.

## Source-only observed QA (no interpolation)

| Statistic | Actual value |
|---|---:|
| Original BPA 2023 five-minute rows | **105,120** |
| Earliest published UTC timestamp | 2023-01-01T08:00:00Z |
| Latest published UTC timestamp | 2024-01-01T07:55:00Z |
| Nonconsecutive five-minute UTC steps | **0** |
| Non-increasing timestamp observations | **0** |
| Unique UTC hour bins | **8,760** |
| Hour bins containing exactly 12 observations | **8,760** |
| Missing BPA BA load observations | **0** |
| Nonnumeric BPA BA load | **0** |
| Nonfinite BPA BA load | **0** |
| Negative BPA BA load | **0** |

The explicit UTC source times cover **2023 Pacific-local calendar year**, shifted +8 UTC hours at the endpoints. **Do not assume this workbook is a complete 2023 UTC calendar year**, or that UTC labels describe intervals beginning/ending at the listed minute. A separate BPA definition and timestamp-convention confirmation is needed before comparing aggregated hourly values against EIA-930 BPAT.

The workbook has two genuine original worksheets. An earlier audit revision assumed there was only one and failed as designed; the successful version preserves the complete workbook while inspecting the `Data` sheet.

## Why this matters

BPA independently publishes **real operations load** over an actual balancing authority area rather than a generic utility retail-customer service area. This can form a stronger BPAT EIA-930 source consistency check than shape-only CEC/HIFLD GIS comparisons, once time and metric semantics are reconciled.

However the BPA site makes clear certain BPA loads served by transfers or scheduled to customers in their own BAs are excluded; do not infer exact EIA demand comparability from label similarity.

The annual 2023 workbook **does not provide** an official BPAT operational BAA control **polygon**. No BA geography/vintage, ERA5 area weights, E3 B2 Ridge/Huber historical prediction, or PyPSA/CMIP6 future effect is scientifically admitted.

## Other source finding in this turn

[AZPS2023 original EIA source audit run 49596169751](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/49596169751) retrieved 8,760 UTC-start hours with 2 authentic negative demand observations. Strict source QA failed; separate report: `reports/C2_E2_2026_12_15_AZPS_2023_NEGATIVE_DEMAND_VERIFIED_SOURCE_AUDIT.md`. Refetched evidence does not mean Wave3 9/9 pass.

## Next exact executable study

1. Explicitly compare BPA `Date/Time (UTC)` and EIA-930 BPAT hourly time conventions; define local-calendar vs UTC-calendar alignment.
2. Produce unambiguous 5-minute->hour mapping in a **source-only** comparison against EIA-930 BPAT 2023, reporting any EIA/BPA load differences and systematic clock offsets; no extrapolation, imputations or physical-control-boundary assumptions.
3. Separately obtain BPA dated control-area **polygon** and metadata, ideally operator-reviewed. BPA transmission corridors and service-area maps remain invalid substitutes.
4. For AZPS2023, investigate the two negative EIA demand observations with data steward or authentic source-revision records.

**Scientific gates remain closed**: historical BPA polygon admission FALSE; metric equivalence FALSE; hourly clock comparability FALSE; multi-grid BA ERA5 weights FALSE; E3 B2 training FALSE; future climate attribution FALSE.

Analysis and test evidence are committed to GitHub; manuscript revisions remain strictly local.
