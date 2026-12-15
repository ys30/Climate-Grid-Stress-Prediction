# C2 E3 B2 — Observed BPA vs EIA-930 BPAT 2023 hourly source contrast

**Real execution:** [GitHub Actions #49597969586](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/49597969586) — **SUCCESS** on 2026-12-15. This is an *original source consistency diagnostic*, not a historical BA footprint, precise weather exposure, or prediction result.

## Authenticated original measurements

- Original BPA 2023 official control area five-minute load workbook, URL:
  `https://transmission.bpa.gov/business/operations/wind/OPITabularReports/WindGenTotalLoadYTD_2023.xlsx`.
  SHA256: `f24f2bfa3cf6e778e6bc3455c6139ffec687b5f8d6dd4b374c0c4c10cbddfb30`.
- EIA electricity/rto/region-data hourly `respondent=BPAT`, `type=D`, refetched via original API with private key and source manifests; derived UTC-start CSV SHA256 `3c82e45964daa79972ec4ef9667a42ddb58727bad236d859e98c986fdf4e266b`.
- Original EIA hourly timestamp **hour-ending**, transformed by subtracting one UTC hour. EIA-930 original published demand is an hourly integrated estimate, whereas BPA source is five-minute power observations. See [EIA definitions](https://www.eia.gov/electricity/930-content/about.html).
- BPA source `Date/Time (UTC)` lists 105,120 five-minute rows, with 12 records per source-listed hour, spanning `2023-01-01T08:00Z` to `2024-01-01T07:55Z`. These are 8,760 local-calendar-aligned hours and **not** a complete 2023 UTC calendar. The source five-minute timestamps are grouped by their listed UTC hour, using arithmetic mean in MW *diagnostically*. The precise interval-start/end convention of the five-minute samples is **not admitted**.
- EIA 2023 UTC-start hours: 8,760 unique, including **24 null demand values** (see October 24–25 UTC), which are retained rather than imputed. With BPA 8-hour UTC edge truncation, zero-shift comparison has **8,728** paired valid observations. Original source bytes and JSON diagnostics were retained as GitHub Action artifacts.

## Source-only numerically observed results

All differences are BPA five-minute simple-hour mean **minus** EIA-930 hourly demand in MW, not the reverse.

| Relative shift of EIA timestamp to BPA hour (hours) | Matched valid hours | Pearson r | Mean absolute difference MW | Mean signed difference MW |
|---:|---:|---:|---:|---:|
| −3 | 8,731 | 0.79107043 | 510.80671 | −75.00224 |
| −2 | 8,730 | 0.89652902 | 358.91977 | −75.00209 |
| −1 | 8,729 | 0.97217345 | 193.77597 | −75.04599 |
| **0** | **8,728** | **0.99932613** | **75.58838** | **−75.09038** |
| +1 | 8,727 | 0.96956911 | 194.63406 | −75.11380 |
| +2 | 8,726 | 0.89261864 | 361.36083 | −75.13740 |
| +3 | 8,725 | 0.78723504 | 515.07308 | −75.16805 |

At shift zero:
- EIA paired mean: **6,582.61079 MW**; BPA paired mean: **6,507.52041 MW**. Wait: the generated variable names in source code are `bpa_hourly_mean_mw` and `eia_hourly_mean_mw`; their reported values are 6,582.61079 and 6,507.52041, respectively. The reported **signed difference −75.09038 MW** is mathematically inconsistent with these labels! 
- The current implementation reports `bpa_minus_eia_mean_mw` by `y-x` with `(t,other,v)` pairs where `other` is EIA and `v` BPA, and therefore gives a negative sign in spite of assigning `mean_a` to the field `bpa_hourly_mean_mw`. The sign and labels **MUST BE CORRECTED IN CODE AND RERUN** before any scientific use.

## Scientific gates

- **NO** historical BPAT operational BAA polygon: BPA operational 5-minute time series does not define an approved geographic control polygon.
- **NO** admission of five-minute timestamp semantics or EIA measurement equivalence. Matching general load curves may indicate direct derivation/shared reporting lineage.
- **NO** historical ERA5 weights, weather joins, E3 B2 model fitting or future CMIP6/PyPSA climate attribution.
