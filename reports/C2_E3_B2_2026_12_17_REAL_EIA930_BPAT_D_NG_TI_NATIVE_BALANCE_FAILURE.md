# C2 E3 B2 — BPAT 2023 EIA-930 D / NG / TI native source audit (2026-12-17)

**Verified Actions:** [#50112376855](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/50112376855) **SUCCESS** for preserving authentic original observations and calculating all diagnostics. The **source accounting identity itself does not pass**; do not equate successful evidence collection with a scientifically validated EIA energy balance.

## Actual inputs, timestamps, source hash

- Source: `https://api.eia.gov/v2/electricity/rto/region-data/data/`, respondent `BPAT`, `type` `D` (demand), `NG` (net generation), `TI` (total interchange), frequency hourly.
- Original API periods retained exactly in CSV; UTC-start conversion only subtracts one hour from the original hour-ending.
- Three-type source CSV SHA256: `55a26f84d3551188f2d96f05f444792ca6b0fc4a05ffe3beadb568c100f394a0`. All source values including nulls and negative interchange are preserved; no gap fill, clipping or default TI=0.
- BPA original 2023 five-minute operational workbook SHA256: `f24f2bfa3cf6e778e6bc3455c6139ffec687b5f8d6dd4b374c0c4c10cbddfb30`, already audited.
- GitHub run artifact includes original EIA three-variable CSV, exact original BPA XLSX, schema manifest, and report JSON.

## Source completeness reveals a second, independent missing-time issue

| EIA original variable | Hour-ending labels converted into UTC-start 2023 | Missing or nonnumeric after join |
|---|---:|---:|
| D | 8,760 | 24 |
| NG | 8,760 | 24 |
| TI | **8,735** | **25** |

- All three types are absent or null at the **same 24-hour** block from 2023-10-24T07:00Z through 2023-10-25T06:00Z.
- An additional **TI-only source period is absent at 2023-03-12T09:00Z**, while D and NG are present there. This is close to the US daylight saving time transition and warrants source timestamp investigation, but temporal proximity does not prove causation.
- **8,735** hours have all three finite numerical source values.
- **8,727** such hours are additionally covered by BPA's locally bounded source workbook.

## Unexpected large EIA source-native energy-balance discrepancy

For the available EIA hours, directly calculate `r_EIA = NG − TI − D`. This was expected to be near zero if the raw API facets use directly compatible BA-operational definitions; it does **not** reconcile:

| Measured quantity | Observed value |
|---|---:|
| EIA native joint hours | 8,735 |
| EIA `NG − TI − D` mean | **−4,036.723412 MW** |
| EIA native balance median | **−4,024 MW** |
| EIA native balance RMSE | **4,123.965771 MW** |

This is too large to be attributed to typical rounding or to the previously identified **75 MW BPA versus EIA total-demand offset**.

On the 8,727 hours with complete EIA three-type and BPA component observations:

| Arithmetic diagnostic, BPA − EIA or native residual | Mean MW |
|---|---:|
| BPA − EIA generation | −55.170675 |
| BPA − EIA reported interchange | −4,014.955868 |
| BPA generation − interchange − load native residual | −0.818956 |
| EIA `NG − TI − D` native residual | −4,035.693824 |
| BPA − EIA reported load | **−75.089675** |

These numbers satisfy the *algebraic* decomposition to rounding precision; that algebra alone does not validate physical measurement equivalence. The large EIA raw component residual could reflect different NG/TI reporting scopes, pseudo-ties, region/facet semantics, data revisions, interchange signs/definitions, or other unverified upstream conventions. It is **not appropriate to assert which cause applies** without inspecting first-party metadata and representative raw values. Most importantly, do **not** attribute the ~75 MW observed demand difference to one of these components yet.

The official general EIA explanation describes demand as net generation minus net interchange, but a general formula does not authorize blindly combining differently scoped or revised historical API series. See https://www.eia.gov/electricity/930-content/about.html and the official reporting instructions.

## Data interpretation and next discriminating test

1. Verify actual `type=NG` and `type=TI` API meanings, original `value-units`, and data-code / respondent / facet semantics for representative hourly 2023 records. Check whether `TI` is a signed *net* interchange under these definitions and whether EIA has a published reporting correction or special BPAT accounting arrangement. No sign flip without source authorization.
2. Explicitly audit D/NG/TI same-hour examples from original source under time-convention variants, report whether this anomaly survives local and UTC clock checks; distinguish missing TI at 2023-03-12T09:00Z.
3. If accurate native EIA accounting still cannot be reconciled, retain a **source semantic failure**; do not use NG/TI data to explain demand or to infer physical energy-balance error.
4. Keep EIA 24-hour null demand unfilled, using BPA as independent publishing/context only.
5. Exact year-specific BPAT operational polygon remains missing. Source-native balances do not grant ERA5 weighting, historical E3 B2 training or future climate attribution.

**Fail-closed scientific status:** EIA native 3-variable identity approved = NO; BPA/EIA component comparability = NO; historical BPAT BA polygon approved = NO; ERA5 weather weights = NO; E3 B2 model = NO. Scientific analysis and evidence remain on GitHub, manuscript revisions local-only.
