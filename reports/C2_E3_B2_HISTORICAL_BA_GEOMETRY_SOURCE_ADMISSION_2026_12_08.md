# C2 E3 B2 — Historical balancing-area weather geography: source choices and admission gate

Updated: 2026-12-08. **Research decision record only. No historical BA polygon obtained, hashed, reviewed, or approved in this commit.**

## Empirical base

The real, cryptographically tracked, retrospectively queried EIA-930 reported-D demand hourly source is now Release-archived for complete 2020 and 2022–2025. Year 2021 is a separate **PARTIAL** Release, with CISO absent EIA hour-ending `2021-11-07T06`, plus three null D source values in the other BAs in November. BA demand comes from AZPS, BPAT, CISO, and SRP. Do **not** use a single near-Sacramento ERA5 cell as CISO-wide weather exposure: the real 2024-02 696-hour CISO EIA × ARCO ERA5 source-clock match proves only matching and source integrity.

The 2024-02 actual 696h source evidence is Release archived at:
https://github.com/ys30/Climate-Grid-Stress-Prediction/releases/tag/c2-e3-b2-real-ciso-eia-arco-era5-feb2024-696h-single-cell-v1

## Candidate historical geometry sources (NOT admitted)

### Candidate G1 — EIA-861 vintage-specific county-based service territories, via PUDL

PUDL's `pudl.analysis.service_territory` documentation explains that annual utility-to-county EIA-861 reports and BA–utility associations are linked with Census county geometries to infer historic BA territories. This is potentially **year-specific** and preferable as a first source for multi-year exploratory footprints, but polygons are **county-resolution inferred service-territory approximations**, not an exact contemporaneous balancing-control boundary. Source:
https://docs.catalyst.coop/pudl/en/v2026.2.0/autoapi/pudl/analysis/service_territory/index.html

Required data objects for each 2020–2025 source year: EIA-861 BA/entity crosswalk, BA–utility association, utility service county assignments, Census county vintage, GeoParquet/GeoJSON original bytes, explicit license, code-mapping table and source SHA. EIA-861 associations must be checked against AZPS/BPAT/CISO/SRP EIA-930 BA codes, especially SRP and AZPS territorial overlap or nested membership. Historic vintage cannot be inferred from most recent 2026 boundary.

### Candidate G2 — HIFLD Control Areas polygons (temporal cross-check)

The HIFLD Control Areas layer is a geometrically concrete BA/control-area polygon source. Public archives describe estimated 2022–2025 time coverage, not a validated 2020–2021 boundary series; this source cannot independently prove a specific early-year geometry or annual BA change. It can be used as a **cross-check**, with license and actual dataset vintage preserved. Sources:
https://www.datalumos.org/datalumos/project/239072/version/V1/view
https://services.arcgis.com/uUvqNMGPm7axC2dD/arcgis/rest/services/Control_Areas_OR/FeatureServer/layers

### Candidate G3 — DOE/WECC illustrative BA maps (visual plausibility checks only)

Maps show approximate geographic location and possible nested/noncontiguous BA regions, but must **not** be hand-traced into approved modeling polygons. A DOE map explicitly warns its boundaries are approximate and illustrative:
https://www.energy.gov/sites/default/files/2022-05/energy-markets.pdf

## Pre-registered QA / model-admission rules

1. **Historical year:** for each year 2020–2025, use same-year source or explicitly justify nearest temporal approximation with vintage uncertainty. Reject implicit propagation of a 2024/2025 polygon backward.
2. **BA code mapping:** verify AZPS, BPAT, CISO, SRP exactly and attach dated crosswalk evidence. Identify gaps where EIA-861, EIA-930 and HIFLD use different reporting concepts.
3. **Polygon topology:** enforce valid geometries, no unreviewed repairs, nonempty connected components, 0.25-degree ERA5 cell area overlap in equal-area projection, and explicit offshore/missing-region handling.
4. **Overlap:** record area intersected among all four BAs. AZPS/SRP and cross-BA overlaps must be explained and reviewed, never silently double counted or silently unioned.
5. **Sensitivity:** compare annual inferred G1 county footprint to G2 contemporary control areas where time-compatible; report area ratio, overlap/IoU, fraction of area under temporal uncertainty, and how weather exposure varies across plausible maps.
6. **Exposure definition:** area-weighted ERA5 `t2m` over reviewed historic polygons is a **geographic proxy**, not customer-weighted or population-weighted exposure. Separate the method and sensitivity for each.
7. **UTC demand/weather timing:** EIA original hour-ending minus 1 hour; ERA5 instantaneous UTC valid time; full UTC-year hourly requirements. No DST clock-hour duplication from local conversion.
8. **Anomalies:** retain CISO missing 2021-11-07T06 EIA hour-ending and AZPS/BPAT/SRP null Nov 2021 values; never fill missing original D. Predeclare complete-local-day/UTC-day exclusions and quantify missingness before event/peak analysis.
9. **Independent admission:** geography review bundle must pass `scripts/c2_e2_geography_evidence_gate.py` and a separate scientific model-use decision. Existing `src/c2_ba_era5_weights.py` refuses model-facing weights otherwise.
10. **No premature training:** until verified *multi-BA, whole-year ERA5* source hours, source/geometry hashes, spatial provenance and time alignment are complete, B2 Ridge/Huber remains blocked. Original November 2026 frozen-model ZIPs stay a separate B1 issue.

## Next executable research artifact

Obtain an official-year EIA-861/PUDL output (year 2024 as first case) with actual geospatial bytes; compute SHA and all four BA mappings before computing ERA5 area weighting. Preserve the data as **candidate geometry only**, not model-approved. Evaluate spatial overlap and compare with HIFLD reference; then extend to each historical year with explicit vintage-specific provenance. The 696-hour real ERA5 source join remains a time/source connectivity audit, not a climate or model finding.

## 2026-12-09 executable candidate-source acquisition

**Official PUDL tabular source names confirmed in public PUDL data dictionary** (these are actual PUDL parquet tables; not a BA boundary polygon):

1. `s3://pudl.catalyst.coop/nightly/core_eia861__yearly_balancing_authority.parquet`: join columns `report_date`, `balancing_authority_id_eia`, `balancing_authority_code_eia`, `balancing_authority_name_eia`. This is required because numeric `balancing_authority_id_eia` **must not be assumed equal** to the EIA-930 four-letter BA codes or utility IDs.
2. `s3://pudl.catalyst.coop/nightly/out_eia861__yearly_balancing_authority_service_territory.parquet`: join columns `report_date`, `balancing_authority_id_eia`, `county_id_fips`, `county`, `state`, `state_id_fips`, `area_km2`, `population`. It provides **county membership**, not source coordinate geometries. Dictionary: https://docs.catalyst.coop/pudl/en/v2026.5.0/data_dictionaries/pudl_db.html#out-eia861-yearly-balancing-authority-service-territory
3. PUDL's documented `pudl_service_territories` tool is a separate geo-processing stage that combines EIA861 BA/county data with Census county shapes to construct GeoParquet. It cannot be silently replaced with area or county centroids: https://docs.catalyst.coop/pudl/en/stable/autoapi/pudl/scripts/pudl_service_territories/
4. HIFLD Control Areas preserved in DataLumos `control-areas-geojson.zip`, 15.1 MB, version V1 distributed 2025-10-21: https://www.datalumos.org/datalumos/project/239072/version/V1/view . Data.gov catalog itself lists last update **2022-10-24**, so **distribution date and underlying data vintage must be kept separate**: https://catalog.data.gov/dataset/control-areas .

**Actual GitHub work now triggered:** `scripts/c2_e3_b2_pudl_eia861_ba_county_candidate.py` and `.github/workflows/c2-e3-b2-pudl-2024-ba-counties.yml` request the two documented original PUDL parquet tables, take **2024 only**, independently join actual BA four-letter identifiers to EIA numeric IDs and then to original county FIPS. The runner must produce SHA-tagged candidate county CSV and a separate audit reporting county coverage and overlaps for AZPS/BPAT/CISO/SRP. It fails closed on missing/duplicate BA IDs or source schema errors. Workflow: https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48353448768

**Execution status at writing: queued, results unobserved.** This code is not itself evidence the four annual numeric crosswalks and county lists exist. No actual county geometry bytes, GeoParquet BA polygons, year-wise spatial overlaps, or area-weighted ERA5 exposures have been obtained or independently approved as part of this acquisition attempt. PUDL `nightly` is mutable; downstream full-source archival and pinned PUDL release provenance remain prerequisites.
