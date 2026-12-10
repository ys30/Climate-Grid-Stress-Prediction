# C2 E3 B2 — Empirical HIFLD vs 2024 PUDL/Census geography contrast (evidence only)

Date: 2026-12-10 UTC. This is a **numerical source-evidence note**, not a manuscript revision or historical balancing-authority geometry approval.

## Successfully observed execution

- Genuine, national PASDA HIFLD Control Areas ZIP: original SHA256 `426dafdddbc86b73a7aed9ba3c51f66d3598021b289aa9e0ccf4784eb897a088`.
- Independently archived 2024 PUDL EIA861 county membership + 2024 Census county-union candidate GeoJSON: SHA256 `81e42abc8d701e79643dad11d3b842d46d23526c0a4137a30135fe587a9e774c`.
- Successful four-BA original geometry contrast: [Actions run 48623040069](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48623040069), [artifact 16442747157](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48623040069/artifacts/16442747157).
- Area/IoU computed in equal-area EPSG:5070. PUDL geometries are whole-county unions; they do **not** partition shared counties into exclusive actual BA control areas.
- HIFLD SOURCE date in all four matched records: 2021-06-21; validation date 2022-06-03; source-reported data YEAR 2020. 2024 source year applies to the *separate* PUDL/Census candidate.

| BA | HIFLD source valid | HIFLD area km2 (unapproved repaired shape for invalid rows) | County-union area km2 | Intersection km2 | IoU | Fraction HIFLD inside candidate | Fraction candidate inside HIFLD |
|---|---|---:|---:|---:|---:|---:|---:|
| AZPS | yes | 127831.061 | 295232.916 | 127810.811 | 0.43288549 | 0.99984159 | 0.43291518 |
| BPAT | **no** (nested shells) | 710609.107 | 716533.119 | 690774.091 | 0.93808254 | 0.97208730 | 0.96405047 |
| CISO | **no** (ring self-intersection) | 331720.423 | 424128.866 | 331659.067 | 0.78186401 | 0.99981504 | 0.78197712 |
| SRP | yes | 26320.449 | 50232.187 | 26315.735 | 0.52383276 | 0.99982089 | 0.52388192 |

### Distinct source-diagnostic observations

- `BPAT` source geometry is invalid: `Nested shells[-122.75831 48.99429]`. Exploratory `make_valid` alters projected area from 720382.0033 km2 to 710609.1068 km2 (delta -9772.8965 km2). **No repair approved.**
- `CISO` source geometry is invalid: `Ring Self-intersection[-116.391103666 33.6416218570001]`. Exploratory `make_valid` alters projected area from 356974.1831 km2 to 331720.4226 km2 (delta -25253.7605 km2). **No repair approved.**
- Earlier original-valid AZPS vs SRP HIFLD overlap: 25442.1133 km2, equivalent to 96.662915% of SRP area. Interpret as source-polygon overlap, not proof of the physical BA operating/dispatch overlap.
- Near-unity fraction of HIFLD covered by coarse whole-county candidate for AZPS/CISO/SRP is a source-scale phenomenon, not a demonstration that either is the more accurate true BA boundary.
- HIFLD vs PUDL/Census vintage mismatch disallows statements of actual boundary changes between 2020 and 2024.
- Historical PUDL 2020–2025 BA×county FIPS membership *sets* were verified unchanged in a separate six-year audit, but that does not prove true operating polygon invariance.

## Scientific gates not passed

1. An independent historical control-boundary interpretation, including independent review of HIFLD geometry repair and individual BA service-area meaning, is absent.
2. Same-year actual BA geometry for all 2020–2025 model years has not been obtained.
3. Neither household/customer-weighted nor grid-demand-weighted ERA5 geographical aggregation is authorized.
4. The raw 2021 EIA-930 source gaps are not fixed by geometric agreement.
5. No Ridge/Huber E3 B2 historical model, future CMIP6 climate effect, or PyPSA scenario finding follows from this source contrast.

All source-audit flags remain **FALSE** for `HIFLD_repairs_approved`, `year_specific_BA_boundaries_verified`, `ERA5_weights_authorized` and `B2_model_training_authorized`.

Next: quantify diagnostic exposure differences across plausible shapes **only after** complete, independently verified hourly multi-cell ERA5 source and audit-specific geographic weights, never silently promote candidate geometry to a scientific model predictor. Keep manuscript and submission revisions local-only.
