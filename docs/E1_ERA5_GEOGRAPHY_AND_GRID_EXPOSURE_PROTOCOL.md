# C-2 E1: audited gridded ERA5 → BA exposure acquisition protocol (2026-11-12)

## Status: engineering implemented; measured full-region ERA5 exposure not yet certified

- Public ARCO-ERA5 single-cell source test: https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/43317179422
- HIFLD geometry candidate discovery: https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/43317462968
- Strict geometry-to-ERA5 grid-weight tests: https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/43317318235
- Strict area-weighted 2 m temperature aggregation tests: https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/43317715313

**These are independently queued GitHub jobs, not evidence of successful ERA5 data acquisition unless their logs, result and artifacts confirm success.** In particular, unit tests on synthetic polygons are never observed BA weather measurements.

## Public weather data source

1. Google Research ARCO ERA5: `gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3`, 0.25-degree latitude–longitude, hourly. Official source: https://github.com/google-research/arco-era5. Source 2 m temperature uses Kelvin; compare its time, grid and version attributes in the source probe and source manifest. A single chosen grid cell for API reachability is explicitly **not** the BA weather exposure.
2. Official ECMWF/Copernicus CDS: dataset `reanalysis-era5-single-levels`; use versioned per-month NetCDF for the weight-aggregation path. https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels. The owner must authorize CDS access and accept terms; no credentials are present or silently invented here. Alternative CDS ARCO subset access: https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels-timeseries?tab=analysis_ready_data.
3. Do not confuse ERA5 **analysis validity time** with one-hour accumulation windows for precipitation/radiation. Air temperature is an instantaneous 2 m parameter; align its timestamp to EIA-930 start-hour by an explicitly documented observational convention and sensitivity check. A temporal shift must never be guessed from temperature values.

## BA geography and scientific exposure estimand

- HIFLD Control Areas (public ArcGIS service): https://services.arcgis.com/uUvqNMGPm7axC2dD/arcgis/rest/services/Control_Areas_OR/FeatureServer/0
- The apparent 2025 version does **not** establish accurate 2020–2025 BA territories, geography stationary over time, or load spatial weights; codes must be reviewed against EIA-930 names and source provenance. It is a **candidate geometry layer** only.
- `src/c2_hifld_geometry_discovery.py` downloads feature metadata and produces suggested BA name matches with `no_auto_mapping=True`; it does not assert approved polygons.
- `src/c2_ba_era5_weights.py` accepts an externally reviewed four-BA GeoJSON `FeatureCollection` where each feature has `properties.ba` equal to AZPS/BPAT/CISO/SRP; plus a provenance JSON containing source URL/vintage/license, exact GeoJSON SHA-256 and signed-off BA-code crosswalk boolean. The script checks values and geometry; no default polygons are fabricated.
- ERA5 cell center coordinates are on the 0.25-degree grid. Compute cell–polygon overlap in EPSG:5070 equal-area projection, and normalize positive weights to sum to 1 within each BA. This is **area-weighted air temperature**, not load-weighted demand exposure. Sensitivity work should compare these with independently identified, population/load-weighted weights where available.
- Geometry source must be stable in a data snapshot and licensed for analysis; **area boundaries are not guaranteed to coincide with power generation/load balancing regions**. Uncertain geography should be propagated in the manuscript, not hidden.

## Hourly aggregation and strict joins

`src/c2_era5_area_aggregate.py` accepts an actual gridded ERA5 NetCDF subset and frozen weight table. It requires:
- ERA5 Kelvin units and exact compatible grid coordinates, no silently nearest fallback or interpolation.
- Hourly UTC observations, no duplicate timestamps, and complete weighted grid coverage for each reported BA-hour. Missing grid values go to an exclusion/audit file.
- Emits `hourly_ba_era5_exposure.csv` (`ba`, `timestamp_utc_start`, `temperature_2m_c`, `exposure_method`, `source_dataset`) with source and weight hashes, accepted by `src/c2_weather_join.py`.
- Existing EIA-930 boundary-reconciled, observed demand hours must be joined via UTC hour keys, *excluding* original blank periods and candidate source anomalies from the primary fit. Raw values remain accessible for quality review and alternate robust sensitivity tests.

## Ready-to-run commands after source authorization

```bash
python -m src.c2_ba_era5_weights --geometry audited_ba_boundaries.geojson \
  --metadata approved_geometry_provenance.json \
  --evidence-root audited_review_documents/ --out outputs/e1_weights

python -m src.c2_era5_area_aggregate --era5 era5_hourly_subset.nc \
  --weights outputs/e1_weights/ba_era5_grid_weights.csv \
  --weights-manifest outputs/e1_weights/weights_manifest.json \
  --out outputs/e1_hourly

python -m src.c2_weather_join --demand audited_raw_eia930_quarantine.csv \
  --weather outputs/e1_hourly/hourly_ba_era5_exposure.csv \
  --out outputs/e1_joined
```

These are **conditional**, not commands already run successfully on observed BA polygons. Until source geometry and actual ERA5 hourly grid coverage are validated, no combined weather–demand panel, calibrated climate effect, prediction or grid stress outcome is claimed.

## Reference for historical source eligibility

Six-year EIA-930 source data + January boundary recovery and contiguous source gaps have already been independently executed and documented in `reports/E0_2023_2024_BOUNDARY_RECONCILIATION_AND_RAW_OUTLIERS.md` and `reports/E0_EPISODE_QA_TO_E1_ERA5_JOIN_GATE.md`.

## 2026-11-29 E2 scientific-evidence fail-closed review gate (new)

**IMPORTANT: No candidate 2018 HIFLD, county-area, or population-proxy geography has been independently approved.** The current E2 weather matching using the six-year 2020–2025 ERA5 panel is a **candidate-exposure common-support sensitivity only**, not load-weighted BA weather or model-ready data.

The weight CLI `python -m src.c2_ba_era5_weights` now *requires* `--evidence-root`; it calls [`scripts/c2_e2_geography_evidence_gate.py`](../scripts/c2_e2_geography_evidence_gate.py) before calculating **any** weights. It rejects missing or tampered geometry SHA-256, invalid/missing BA polygons, non-HTTPS declared source, undeclared study years, missing intended exposure definition, unapproved historical boundaries, and missing/unsigned/incorrectly hashed independent review documents. The scientific gate remains **BLOCKED** until independent evidence is actually provided.

The same JSON named by `--metadata` must retain the original `validate_meta` declarations (e.g. `code_crosswalk_reviewed`, `historical_vintage_reviewed`, `spatial_overlap_reviewed`, `topology_repair_reviewed`, `exposure_interpretation_reviewed` plus their actual documented review references). New required additional keys are `target_years: [2020,2021,2022,2023,2024,2025]`, `historical_boundaries_approved` (only true after an actual independent review), `target_estimand` (choose exactly one from `BA_area_weighted_2m_temperature`, `BA_residential_population_weighted_2m_temperature`, `BA_utility_load_weighted_2m_temperature`), and `reviews` with entries for all five review domains: `historical_vintage`, `code_crosswalk`, `topology_repair`, `spatial_overlap`, and `exposure_interpretation`. Each must identify a relative-path `file` under the evidence root, exact file `sha256`, `reviewed: true` *only if truly signed off*, and the actual `reviewer`. The tool refuses path traversal and absolute review file paths.

This is **engineering evidence validation, not an authority capable of independently confirming historical operating BA geographies**. A self-asserted review still requires human source evaluation: independent utility/BA or GIS evidence must establish 2020–2025 boundary scope, polygon repairs, AZPS–SRP near-overlap, and whether the weight estimand relates to regional electrical demand. Source flags **must not be switched to true merely to run an experiment**. Existing E1 exploratory geometry workflows are separate and remain explicitly `UNAPPROVED`.

## 2026-11-29: formal scientific-geography admission versus document integrity (updated gate)

Two levels must not be conflated:

1. **Evidence-document integrity:** the new source-hash gate can show that supplied review files match SHA-256 checksums, contain a proposed target-year scope, identify all four BA polygons and provide a six-pair overlap diagnostic. These facts alone do not prove that the supplied geometries match 2020–2025 electrical operations or electricity-load exposure. A dossier can be internally consistent and still wrong.
2. **Independent scientific approval:** confirmation of historical BA operating geography and load-relevant exposure requires independent external documentary/operator evidence, including different BA and utility membership through time. Until that separate adjudication exists, `model_admission = BLOCKED_PENDING_INDEPENDENT_SCIENTIFIC_APPROVAL` **regardless of file-level checks**. The primary `src/c2_ba_era5_weights.py` CLI now rejects even artificially SHA-complete review bundles while the scientific decision is blocked. The explicitly named **exploratory** workflows can still produce unapproved candidate comparisons but cannot be described as approved BA temperature or model training input. A new regression test exercises the complete-but-unapproved scenario and asserts no weight output is created.

**Authoritative scope boundary.** The [EPA eGRID2023 Technical Guide](https://www.epa.gov/system/files/documents/2025-01/egrid2023_technical_guide.pdf) explicitly cautions that BAs are not strictly geographically based and that its BA-specific shapefiles are unavailable for that reason; [EPA eGRID map FAQ](https://www.epa.gov/egrid/frequent-questions-about-egrid) also describes representational and approximate boundaries. The historical [PUDL BA service territory derivation](https://docs.catalyst.coop/pudl/en/v2026.2.0/autoapi/pudl/analysis/service_territory/index.html) uses EIA-861 BA/utility/county mapping combined with US Census county geometry to **infer** historical extent, not independently measured electric load allocation. Neither source alone closes the BA operational geography or load-weighted exposure gate. A defensible study may predeclare and compare **multiple approximate exposures** as sensitivity analysis rather than falsely naming one perfect BA boundary. Source dated 2025 or inferred with 2024 Census polygons is NOT proof of exact 2020–2025 operational polygons.

**Actual project evidence:** the archived 2018 HIFLD-versus-2024-Census four-BA polygon audit ([successful original Actions run 43652536420](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/43652536420), artifact 14137175554) found candidate Jaccard overlaps **AZPS 0.4329222; BPAT 0.9226279; CISO 0.7578097; SRP 0.5238444**. These are observed *proxy geometry disagreements*, not measurements of historical grid boundary error. The source file's model-use approval flags remain false; never flip them merely to unblock tests.
