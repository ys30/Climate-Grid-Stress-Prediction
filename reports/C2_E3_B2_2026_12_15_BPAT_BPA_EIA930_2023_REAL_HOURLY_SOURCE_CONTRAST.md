# C2 E3 B2 — Observed BPA vs EIA-930 BPAT 2023 hourly source contrast

**Final corrected execution and mathematical consistency gate:** [GitHub Actions #49598476830](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/49598476830) — **SUCCESS** on 2026-12-15. Earlier diagnostic run [#49597969586](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/49597969586) first established the raw correlations but had source-mean labels inverted. This is an *original source consistency diagnostic*, not a historical BA footprint, precise weather exposure, or prediction result.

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

At zero hour-shift, the corrected source labels are:
- **BPA hourly mean = 6,507.52041 MW**.
- **EIA-930 hourly mean = 6,582.61079 MW**.
- BPA − EIA **−75.09038 MW**, sample median **−73.91667 MW**, MAE **75.58838 MW**, RMSE **83.02130 MW** and Pearson correlation **0.99932613**.
- Mean relative difference against the EIA denominator **−1.16222%** (mean of paired hourly percent differences).

The first successful contrast workflow reported the correct signed difference but inverted the labels of its two source means. This was found during evidence-report verification, fixed in source commit `eeadc823`, and a numerical sign/label CI assertion was added in `b8beab9d`. The corrected source workflow **#49598476830 passed** the new assertion for all seven relative clock-shift scenarios: `BPA hourly mean − EIA hourly mean = BPA−EIA mean difference`, within rounding tolerance. Earlier source-mean field labels must not be cited.

Monthly mean BPA−EIA biases range from approximately **−62.10 MW** (September) to **−87.85 MW** (January), with positive correlation exceeding 0.997 each month in this observed run. This persistent offset may reflect measurement definitions or derivation differences; its cause is **not established**.

## Scientific gates

- **NO** historical BPAT operational BAA polygon: BPA operational 5-minute time series does not define an approved geographic control polygon.
- **NO** admission of five-minute timestamp semantics or EIA measurement equivalence. Matching general load curves may indicate direct derivation/shared reporting lineage.
- **NO** historical ERA5 weights, weather joins, E3 B2 model fitting or future CMIP6/PyPSA climate attribution.
