# C2 E2 — BA geographic exposure evidence admission: fail-closed review integration (2026-11-29)

## Why this change is needed

C2 now uses actual 2020–2025 ERA5 reanalysis and real 2023–2025 EIA-930 hourly D/DF source to characterize weather proxy and forecast-error overlap. These real original-source studies DO NOT validate the **2018-vintage HIFLD candidate operating BA polygons** for 2020–2025, nor prove that area-weighted weather corresponds to BA electricity-load-weighted exposure. Previous real A/B/C geographic sensitivity results found that AZPS–SRP candidate masks overlap and spatial choices move temperature values. All existing geographic approval gates remain CLOSED.

## Substantive changes actually committed

- New [`scripts/c2_e2_geography_evidence_gate.py`](../scripts/c2_e2_geography_evidence_gate.py) audits the exact original GeoJSON SHA-256, four named AZPS/BPAT/CISO/SRP geometries, polygon validity, original source URL/vintage/license, study year range 2020–2025, intended weather-exposure estimand and **five independently inspectable SHA-pinned review documents**: historical vintage, BA code crosswalk, topology repair, polygon overlap and load relevance/exposure interpretation. Per-review reviewer/sign-off declarations are required; absolute paths and traversal outside evidence root are rejected.
- Numeric overlap is recomputed from supplied, unmodified source geometries using EPSG:5070 equal-area projection; six BA-pair intersection areas and both directional overlap fractions are emitted. This does not pretend that any overlap is intrinsically erroneous. Raw source geometry is never modified without documented repair.
- The existing actual [`src/c2_ba_era5_weights.py`](../src/c2_ba_era5_weights.py) **now requires `--evidence-root` and performs the extra checks before emitting any new model-facing weights**. Its earlier independent scientific sign-off fields are still checked; a self-asserted boolean-only old metadata file is insufficient. Existing `src/c2_exploratory_grid_weights.py` continues as a separate **explicitly unapproved** scientific sensitivity workflow; it is not granted geographic/model admission.
- Six locally executed synthetic test cases passed: unchanged but scientifically unapproved candidate geometry remains blocked; tampered independent review hash rejected; tampered geometry hash rejected; path traversal rejected; unsupported Boolean-only review assertions insufficient; incomplete BA geometry rejected.
- The existing [geographic/ERA5 protocol](../docs/E1_ERA5_GEOGRAPHY_AND_GRID_EXPOSURE_PROTOCOL.md) is updated to specify the review-bundle requirements. These engineering checks prove evidence FILE integrity and reported overlap, **not human source authenticity or appropriateness of historic boundaries**.

## CI isolation

Initial 2026-11-29 E1 geometry and exploratory workflows failed when they discovered **all 569 unrelated repository tests**. Failure logs included missing optional packages such as `requests` and `openpyxl` in unrelated scripts; **that is not evidence the BA geography gate itself failed**. Both specialized workflows have now been restricted to `test_ba_era5_weights.py` and `test_c2_e2_geography_evidence_gate.py` by filename-discovery, to avoid accidental reliance on a `tests/__init__.py` package. Independent comprehensive CI still exists and is separately responsible for full-suite dependencies.

- Specialized geo weight tests: https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46282505822
- Exploratory original-source geometry: https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46282509964

At the time of this report **both specialized reruns were queued**. Do not claim CI green unless the live run reaches completion.

## Current scientific admission decision

**`GEO_HISTORICAL_BA_FOOTPRINT = BLOCKED`; `GEO_LOAD_RELEVANCE = BLOCKED`; `E2_WEATHER_MODEL_ADMISSION = BLOCKED`.** No independent human historical boundary and electricity-load exposure sign-off exists here. The next operational action is to gather dated BA-specific boundary provenance and five review documents, distinguish geography from utility service counties, and validate true source vintage and 2018–2025 crosswalk. No “reviewed=true” flags were fabricated or set as true in this work.

Once independent input becomes available, a strict review CLI can be executed:

```bash
python scripts/c2_e2_geography_evidence_gate.py \
  --geometry independent_ba_boundaries.geojson \
  --evidence independently_reviewed_geography_metadata.json \
  --root independent_review_documents \
  --output outputs/e2_geo_evidence_audit.json

# Only when all independently sourced reviews really exist:
python -m src.c2_ba_era5_weights \
  --geometry independent_ba_boundaries.geojson \
  --metadata independently_reviewed_geography_metadata.json \
  --evidence-root independent_review_documents \
  --out outputs/e1_weights
```

This change improves source accountability without changing any E1 ERA5 source rows, E2 historical operator scores, PyPSA models or prior regression conclusions.

## Independent original-source test: real 2018 HIFLD vs 2024 Census candidate masks

The existing **original-source geometric comparison** [Actions run 43652536420](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/43652536420), artifact **14137175554**, was independently redownloaded and the **exact 1,022-byte original artifact ZIP** SHA-checked to `c8f6011dcc4611773e64d7efbfd1a585b082f09548133f708c647ee277f54c3c`. ZIP CRC, four BA rows, three independent overlap identities (`intersection / A`, `intersection / B`, and `intersection / union`), and **all source flags false** were checked from original bytes. Manifest source geometry SHA: HIFLD `136300510a2ae92876eabb28feef2da947c8b27516be4591722f7b13e396090b`; county candidate `7f7cc843e3a6db958ad71a8dce5b98df882bb20bead0b1775319562427f95cca`.

| BA | Real HIFLD-vs-Census polygon Jaccard | HIFLD area covered by county proxy | County proxy covered by HIFLD |
|---|---:|---:|---:|
| AZPS | 0.4329222 | 99.98768% | 43.29453% |
| BPAT | 0.9226279 | 97.24092% | 94.74301% |
| CISO | 0.7578097 | 99.99853% | 75.78181% |
| SRP | 0.5238444 | 99.98609% | 52.38826% |

These are **different candidate masks**, not independently validated operating balancing areas. The county proxy contains almost all the HIFLD candidate for AZPS/CISO/SRP but adds substantial coverage, so it must not be substituted for historical BA demand geography. The genuine artifact itself records `approved_for_BA_demand_weather_model=false` and every BA row records both source-mask approvals and `model_ready=false`.

**Scientific result: no geography approval was achieved.** Actual independent source re-ingestion strengthens the auditable **BLOCKED** status and documents the magnitude of spatial proxy uncertainty. A new full-six-year A/B or A/B/C real ERA5 analysis would require actual historical grid weights for both alternative geometries; merely having this area-overlap CSV cannot generate validated hourly exposure.

## Follow-up: scientific model-use bypass fixed, with authoritative scope evidence

Previously the review file audit could theoretically report `evidence_complete=true` based on a self-declared metadata package while the returned `model_admission` remained `BLOCKED_PENDING_INDEPENDENT_SCIENTIFIC_APPROVAL`. The downstream original model-facing [weight CLI](../src/c2_ba_era5_weights.py) checked *only* `evidence_complete`, creating an unintended **approval bypass** if an internally consistent but independently unverified dossier was supplied. **This is now fixed**: the weight CLI separately requires `model_admission == "APPROVED"`, and explicitly rejects source weight generation while scientific admission is BLOCKED, even when all review-file hashes match. A new offline [regression test](../tests/test_c2_e2_geography_evidence_gate.py) injects an internally complete but blocked dossier and asserts no weight builder executes or output directory exists. This preserves E1's original explicitly `UNAPPROVED` sensitivity tooling rather than silently granting it model eligibility.

Authoritative independent source check: the [EPA eGRID2023 Technical Guide](https://www.epa.gov/system/files/documents/2025-01/egrid2023_technical_guide.pdf) says that BAs are **not strictly geographically based**, hence BA-specific mapping shapefiles are unavailable in that database. The [EPA eGRID map FAQ](https://www.epa.gov/egrid/frequent-questions-about-egrid) warns representational regional borders are approximate. The [PUDL EIA-861 service territory analysis](https://docs.catalyst.coop/pudl/en/v2026.2.0/autoapi/pudl/analysis/service_territory/index.html) infers BA service areas from annually reported utility-county memberships; neither an official operating BA polygon nor time-resolved electricity demand allocation is directly measured there. Therefore HIFLD, county-area and county-population proxy A/B/C sensitivity is useful, but **a successful polygon QA is not an empirical approval of electricity-load weather exposure**.

The dedicated geometry CI runs were already [successful: weight unit contracts 46282505822](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46282505822) and [exploratory geographic original-source 46282509964](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46282509964). The **additional approval-bypass regression** was committed afterward; verify its newer individual CI status separately. No historical boundary or independent operator evidence has been invented or approved.
