# C2 E3 B2 — Independent California Energy Commission CALISO geometry evidence (no scientific admission)

Date: 2026-12-10 Mountain / 2026-12-11 UTC. **Verified successful GitHub run:** [48677698249](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48677698249).

## First genuinely independent state-government polygon reference for CISO

Original official California Energy Commission (CEC) GIS ArcGIS FeatureServer `Balancing_Authority/FeatureServer/0`:
`https://services3.arcgis.com/bWPjFyq029ChCGur/arcgis/rest/services/Balancing_Authority/FeatureServer/0`

Public state listing: `https://data.ca.gov/@california-energy-commission/california-electric-balancing-authority-areas-retired`.

Official GIS layer metadata shows last spatial data edit **2021-08-03**. This is not proof that the actual CISO operating boundary was stable from 2020 to 2025. The catalog now marks this dataset **retired**, so the source is independent but not authoritative for a specified E3 historical-model year.

The query `NAME='CALISO'` returns **two** individual polygons:

- OBJECTID 2, MultiPolygon, **invalid**: `Ring Self-intersection[-120.293330587767 37.3153823794943]`.
- OBJECTID 8, Polygon, **valid**: exceptionally small ~0.00005 km². It must not be discarded silently despite its tiny area.

Original source metadata JSON SHA256 `5d6090071f0201c2d4049399e6bd44f0251d0d9d4972d94cd5acd6457030ea19`.
Original CALISO query GeoJSON SHA256 `3070e9c809a93393d750056d561ec5c34ea617b6c6c4a1a5b8cc204a3baf454e`.
Original PASDA HIFLD SHA256 `426dafdddbc86b73a7aed9ba3c51f66d3598021b289aa9e0ccf4784eb897a088`.
Original PUDL/Census 2024 candidate GeoJSON SHA256 `81e42abc8d701e79643dad11d3b842d46d23526c0a4137a30135fe587a9e774c`.

Both the CEC and HIFLD CALISO/CISO polygon sources have **invalid original geometries**. A 2×2 sensitivity matrix therefore represents *independently sourced shapes under alternative exploratory topology repairs*, **not a ground-truth arbitration**.

## Actual equal-area EPSG:5070 spatial comparison

The first method labels the CEC polygon repair; the second labels the original HIFLD CISO polygon repair.

| CEC method | HIFLD method | CEC area km² | Intersection km² | IoU |
|---|---|---:|---:|---:|
| make_valid | make_valid | 331712.36994 | 324980.43961 | **0.960195539** |
| make_valid | buffer(0) | 331712.36994 | 326285.65159 | 0.932849814 |
| buffer(0) | make_valid | 343581.85356 | 325643.67330 | 0.931318923 |
| buffer(0) | buffer(0) | 343581.85356 | 338155.13522 | **0.966784636** |

Additional checks:

- CEC two exploratory repair variants differ by **11,869.48362 km²** (spatial symmetric difference), with method-to-method IoU **0.965453695**.
- HIFLD two exploratory variants differ by **12,625.83089 km²**.
- Only **1,305.21198 km² (10.34%)** of HIFLD's buffer-only region is contained in the CEC make_valid version.
- **12,511.46192 km² (99.09%)** of that same buffer-only region is contained in the CEC buffer(0) version.
- The CEC make_valid shape vs 2024 PUDL/Census county union has IoU **0.781775076**; CEC buffer(0) shape vs county union **0.809755489**.

## Interpretation and critical caution

The independent state source confirms a remarkably similar geographic *shape under matching generic repair choices*, but **the choice of repair algorithm drives the conclusion in both sources**. In particular the apparent high 0.96+ IoU for same-method comparisons cannot be treated as independent validation of the topology choice, because both original polygons are invalid and the same generic procedure may impose similar semantics on their related geometries. Indeed, the two sources might share underlying source geometry lineage; independence of publishing institution does not prove independence of original cartographic inputs.

An unreviewed 'CALISO' state map is not by itself a true date-specific 2020–2025 BA operational boundary. Neither the newer CEC `Balancing Authority Areas` map/document nor the retired feature service resolves that gap without dated operator verification.

For BPAT, the BPA official BA service webpage, official maps page, and publicly available BPA GIS Data Hub were located as potential independent sources; none has yet yielded a SHA-pinned, time-vintage-validated exact BPAT BAA polygon in the workflow. BPA *service territory* and BPA *transmission corridors* must **not** be conflated with the BPAT balancing-authority dispatch/control area.

**No scientific gate passed:** independent historical BA geography approval FALSE; CEC/HIFLD repairs approval FALSE; model-facing ERA5 exposure authorization FALSE; E3 B2 Ridge/Huber training authorization FALSE. Future weather/PyPSA scenario conclusions remain blocked pending source and temporal review.

## Next verification

1. Locate/calibrate whether CEC GIS and HIFLD CALISO/CISO derive from the same underlying feature class; seek metadata lineage. Do not claim independent shape confirmation until this test.
2. Seek dated CAISO tariff/BA footprint records or operator-issued GIS, review disputed Inyo/Stanislaus/Sacramento/Riverside differences against operational boundaries.
3. Identify actual BPAT BAA polygon from BPA GIS portal with proper classification and temporal vintage; reject power marketing service area / transmission network as replacements.
4. Conduct ERA5 exploratory-only multi-cell spatial sensitivity after hourly source and clock evidence are complete; do not train the historical E3 model early.

Analytical code, test logs and original machine-readable evidence are in GitHub Actions; **manuscript revisions remain local-only**.
