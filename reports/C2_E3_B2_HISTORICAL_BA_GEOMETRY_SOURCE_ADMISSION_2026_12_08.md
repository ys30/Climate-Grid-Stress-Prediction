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

## December 9: empirical 2024 PUDL county membership verified; first actual county polygon assembly triggered

The [real EIA861/PUDL 2024 county source acquisition #48353448768](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48353448768) **completed successfully**. Its actual [source artifact #16310166367](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48353448768/artifacts/16310166367) contains a source candidate CSV plus the source and execution audits. Recorded results, from actual GitHub runner logs, are:

| EIA-930 candidate BA | 2024 same-year EIA-861 BA numeric ID | County member rows |
|---|---:|---:|
| AZPS | 803 | 15 |
| BPAT | 1738 | 109 |
| CISO | 2775 | 58 |
| SRP | 16572 | 3 |
| **Total** | | **185** |

Source candidate CSV runner SHA256: `262effd4d02900ad4630e434c58f272b1067bc4e0acfc5607f208559f7743e65`. Actual PUDL `nightly` source retrieval timestamp was `2026-12-09T16:50:08.060430+00:00`; this is a retrieval time, **not** proof of frozen upstream source-table versions. There are 3 multiply-associated county FIPS: `04007`, `04013`, `04021`. Their shared BA associations require explicit review rather than automatic exclusive allocation.

**Geography progression:** `scripts/c2_e3_b2_real_2024_county_union_geojson.py` and [candidate geographic assembly workflow #48359210225](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48359210225) now independently download the original 185-row verified PUDL evidence artifact and the real U.S. Census 2024 cartographic counties (`cb_2024_us_county_500k.zip`; original source byte SHA recorded) and join county FIPS to actual 2024 Census county polygon geometries. For each of four EIA BA candidates, a simple union of its source-mapped counties is saved as GeoJSON and pairwise overlap is measured in EPSG:5070 equal-area projection. A new source evidence Release is permitted only after all original source hash/BA/FIPS/overlap/geometry QA checks pass; the source-run status was **queued** at this report update. **Do not claim polygons successfully obtained or Release completed until the actual runner confirms.**

**Methodological limitation:** An EIA-861 county reported as associated with a balancing authority may contain multiple balancing authorities' service territories. The county-union geometry includes whole county polygons, is intentionally labeled **CANDIDATE, not historic BA control area**, and therefore can exaggerate spatial footprint and cross-BA overlap. Such exploratory inferred boundaries are **not approved** for physically representative ERA5 BA-wide weather exposure, even if the Census geometry build succeeds. Independent boundary interpretation and sensitivity assessment against contemporary HIFLD polygons remain outstanding. No model training authorization is implied by public Census geometries or a successful data pipeline.

## 2026-12-09: genuine 2024 county GeoJSON constructed and archived; annual source history audit started

The [2024 actual PUDL/Census geometry run #48359210225](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48359210225) has **completed successfully**, including its independent original source SHA and four-BA county union gate and its GitHub Release upload. [Candidate geometry Release](https://github.com/ys30/Climate-Grid-Stress-Prediction/releases/tag/c2-e3-b2-2024-pudl-eia861-census-counties-GEOMETRY-CANDIDATE-NOT-BA-v1) contains source PUDL 2024 BA county membership, original U.S. Census 2024 cartographic county ZIP, four candidate union GeoJSON regions, and explicit original source/audit hashes. Census ZIP SHA256 reported by runner: `da4051717caec55c75e3748c3608c2a3dbde8d1ff401bbaf4f952e3c3fb63ef1`; candidate GeoJSON SHA256: `81e42abc8d701e79643dad11d3b842d46d23526c0a4137a30135fe587a9e774c`.

Of 185 real PUDL BA×county memberships, **182 unique FIPS** occur, with three shared Arizona county FIPS `04007`, `04013`, `04021`. AZPS 15 county memberships and SRP 3 memberships generate **50,232.187 km² candidate overlap** under EPSG:5070 (IoU `0.1701442646`); the remaining five pairwise candidate intersection areas are zero. This is explicitly **inferred county-union intersection, NOT independently verified overlap of true BA boundaries**. Candidate CISO and BPAT unions are multipolygons, AZPS/SRP single polygons in the underlying genuine county geometry.

A regionally named ArcGIS `Control_Areas_OR` FeatureServer layer was inspected (https://services.arcgis.com/uUvqNMGPm7axC2dD/arcgis/rest/services/Control_Areas_OR/FeatureServer/layers); it is NOT treated as a validated nationwide four-BA HIFLD boundary source. The DataLumos archive of HIFLD Control Areas (https://www.datalumos.org/datalumos/project/239072/version/V1/view) is an independently citable preserved 2025 distribution of an older control-area dataset, not proof of 2025 boundary vintage. The candidate four-BA county union **still lacks a genuine independent HIFLD matching/crosswalk/spatial IoU**.

A new **actual annual, not merely hypothetical**, PUDL BA–county source matrix [2020–2025 run #48387844152](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48387844152) has been initiated to test whether same-year BA code→numeric ID and county FIPS records exist for **each of the six years**; it uses isolated per-year fail-closed jobs and archives source CSV and SHA evidence for each passing year. At the time of writing the run was **queued** and **no 2020–2023/2025 county membership results were confirmed**. The first creation of the workflow had a malformed matrix and failed at YAML parsing; this was corrected in commit `837a1e44` before the new run. This is pipeline QA, not a claim of historical geometry or ERA5 admission.

## December 10 checkpoint: six genuine annual PUDL source pulls passed; exact FIPS comparison pending

The six-job [real 2020–2025 PUDL EIA861 BA-county source history workflow #48387844152](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48387844152) is **completed/success**, with independent successful annual jobs for **2020, 2021, 2022, 2023, 2024, and 2025**. Each run produced SHA-identified original county membership CSV, source manifest and acquisition status as separately downloadable artifacts. All six annual source audits report 185 BA×FIPS candidate membership rows and 3 FIPS associated with multiple BAs. **Equal counts do NOT by themselves prove equal actual FIPS sets.** These are real historical *tabular-source* snapshots requested from mutable PUDL nightly datasets on 2026-12-09, not historical frozen BA operational polygons.

To inspect actual membership changes rather than assuming none, new `scripts/c2_e3_b2_reconcile_sixyear_pudl_counties.py` and [six-year FIPS reconciliation+durable archive workflow #48601377278](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48601377278) have been committed and triggered. The workflow downloads all six verified year-specific original artifacts by exact name and source-run ID, recomputes original CSV SHA, checks annual BA code/numeric ID/FIPS consistency and shared counties, and computes **per-BA county additions/removals for all adjacent years plus every year versus 2024**, with explicitly negative model/geography approval. Only after actual recomputation succeeds will it publish a separate **SOURCE-ONLY** GitHub Release of the exact original six-year artifacts and detailed difference report.

**At this checkpoint #48601377278 was queued.** Therefore no observed zero-change conclusion, annual-change direction, or successful durable six-year comparative source Release is claimed. The 2024 real Census county-union geometry remains only a candidate; geography model admission still requires independent year-specific BA boundary evidence and HIFLD/other source spatial check.

## December 10: real year-specific PUDL FIPS sets proven identical, SHA-audited Release published

**Full source-year comparison result:** The Python comparator in `scripts/c2_e3_b2_reconcile_sixyear_pudl_counties.py` independently rehashed all six downloaded original-year EIA861 county CSVs plus associated source manifests and county/BA numeric ID crosswalk. The actual runner on [2020–2025 FIPS audit #48601377278](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48601377278) verified all **six** genuine source-year packages. Comparing per-BA **exact sets** of five-character county FIPS codes (not only counts) yielded **zero additions and zero deletions** for AZPS, BPAT, CISO and SRP across **each of five adjacent-year boundaries** (2020→21, 2021→22, 2022→23, 2023→24, 2024→25). In every year the source contained AZPS=15, BPAT=109, CISO=58, SRP=3 county memberships, 185 BA×county entries in total. All years have three overlapping county memberships. The recomputation generated the original observed [six-year audit artifact #16430658403](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48601377278/artifacts/16430658403).

**GitHub release issue and resolution:** The original run completed SHA/FIPS comparison, verified scientific admission flags, constructed source archive and uploaded the audit artifact successfully, but failed at `gh release create` with GitHub **HTTP 500** and left a zero-asset draft. The release workflow was updated to detect and repair **only** that empty draft, without replacing published source records. The clean [successful source-audit + Release run #48602784862](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48602784862) then completed all steps. The publicly accessible [six-year real PUDL county-source history Release](https://github.com/ys30/Climate-Grid-Stress-Prediction/releases/tag/c2-e3-b2-pudl-eia861-real-2020-2025-county-membership-audit-NOT-BA-geometry-v1) is **published, not draft**, with two assets: `PUDL_REAL_EIA861_2020-2025_BA_COUNTY_MEMBERSHIPS_SOURCE_ONLY.zip` (GitHub SHA256 `d4900f74eafec1777355b9b1fcd0b76c288b26dca2294fb65f4cb023f5cb1e68`) and `SHA256_AND_LIMITATIONS.json` (GitHub SHA256 `468341c31e980e964b4815f3145c5d2da787dde46f3e5764b0150fb03d8b82ae`). Source six-year county history is now durable.

**Conservative interpretation:** PUDL annual county membership lists are **unchanged for the four mapped BAs**, but that finding **does not validate invariance of actual intra-county BA control territory**, utility customer/feeder locations, operators, or load-weighting, nor freeze upstream PUDL `nightly` source bytes. The 2024 Census county-union candidate still has AZPS/SRP area overlap (50,232 km², inferred county scale), and no historical HIFLD BA polygon comparison or independent scientific geography approval has yet occurred. Thus no actual BA-wide ERA5 weights or B2 Ridge/Huber training are authorized. The appropriate next work is a sourced and dated independent BA boundary geometry cross-check with geometry/area overlap sensitivity, rather than copying county unions into scientific model covariates.

## December 10: public HIFLD archived source-access test failed safely (HTTP 403)

Analysis/QA-only code `scripts/c2_e3_b2_hifld_control_areas_source_probe.py` and [source availability workflow #48603989452](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48603989452) executed successfully and saved a machine-readable forensic status. **The actual archive acquisition did not succeed**: the DataLumos original file's documented `/download/terms` link returned **HTTP 403 Forbidden** to the CI runner. `verified_zip_source=false`, `HIFLD_geospatial_features_inspected=false`, `PUDL_2024_spatial_IoU_calculated=false`, and `model_training_authorized=false` remain explicitly recorded. The underlying public archive has a citeable DataLumos DOI `10.3886/E239072V1-192920`, but a landing page and DOI are **not** original spatial geometry bytes. No HIFLD boundary or valid PUDL-HIFLD IoU is claimed. Obtain a legitimate openly downloadable, licensed copy or user-supplied source file with provenance before spatial verification; do not bypass the download terms or treat the regional ArcGIS `Control_Areas_OR` map as the national HIFLD file.

**Workflow separation requested 2026-12-10:** the GitHub repo remains the home of analytical scripts, data, tests, numeric results and source audits; manuscript prose and revisions are maintained as separate local downloadable artifacts and **will not be committed to the GitHub manuscript directory in subsequent work**. This is an analysis evidence note, not a manuscript edit.
