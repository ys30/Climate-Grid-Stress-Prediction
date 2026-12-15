# C2 E3 B2 — Provenance and operational-boundary source adjudication (2026-12-15)

**Scope:** source qualification and falsification tests, not a manuscript update, historical boundary admission, or ERA5-weight construction.

## Status and rationale

Previous run [48677698249](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48677698249) successfully compared the *retired* California Energy Commission (CEC) `Balancing Authority` layer with original HIFLD CISO polygons. Original GIS validity failures exist in both data sources. Two repair algorithms give CEC/HIFLD IoUs 0.960195539 (`make_valid` both) and 0.966784636 (`buffer(0)` both), while mismatched repair methods give 0.932849814 and 0.931318923. This is **not** independent operational validation.

### Evidence review: CEC source lineage

1. **Direct source confirmed**: CEC ArcGIS `Balancing_Authority/FeatureServer/0`, layer metadata:
   https://services3.arcgis.com/bWPjFyq029ChCGur/arcgis/rest/services/Balancing_Authority/FeatureServer/0
   Official layer data last edited **2021-08-03**. Query `NAME='CALISO'` produces two polygon features, IDs **2 and 8**, one invalid self-intersecting. CEC's California Electric Balancing Authority Areas catalog now states **Retired**.
   https://data.ca.gov/@california-energy-commission/california-electric-balancing-authority-areas-retired
2. **Potential HIFLD dependence but wrong layer**: A *separate* CEC dataset **Electric Load Serving Entities (IOU & POU)** explicitly credits HIFLD electric-retail-service-territory source material and warns mapped boundaries are approximate:
   https://catalog.data.gov/dataset/electric-load-serving-entities-iou-pou
   This is relevant to institutional mapping practices but **not evidence that the CEC `Balancing_Authority` layer itself reused HIFLD Control Areas polygons**. Nor does it mean retail-service territory is BA balancing territory.
3. **CEC BALANCING-AUTHORITY geometry data lineage**: original digitization/source feature class, transformation history and HIFLD dependence **NOT ESTABLISHED** from the observed service metadata. The matching topological defects and high same-method overlap warrant a *lineage check*; they do not prove common origin or independent corroboration.
4. **Source interpretation**: publisher independence = true (CEC versus HIFLD/PASDA original distribution); geometric source independence = **unknown**; historically authoritative CISO control footprint for any of 2020–2025 = **not verified**.

### Evidence review: BPAT operational definition

5. Bonneville Power Administration (BPA) official Balancing Authority Area Services:
   https://www.bpa.gov/energy-and-services/transmission/ancillary-services/balancing-authority-area
   BPA explicitly describes BAA services for generators connected both directly to BPA's FCRTS *and* to other utilities, and separately treats BA changes and service agreements. This shows the operational-control boundary cannot automatically be equated with transmission asset corridors, federal power sales footprint, county membership, or distribution service territory.
6. Existing raw HIFLD BPAT polygon remains invalid with nested shells, and the two repair approaches differ in 4,886.44826 km², principally Clackamas County, Oregon (4,871.69083 km²). A dated BPA-produced **BAA control-area polygon** has **not** been confirmed. The official webpage is an operational definition and source lead, **not** a downloadable historically-validated GIS polygon.

### Other research leads (not admitted polygons)

- Department of Energy Balancing Authority Lookup Tool, designed for facility-to-BA lookup, **not** a full-grid time-vintage polygon dataset: https://www.energy.gov/cmei/femp/balancing-authority-lookup-tool
- CEC newer `Balancing Authority Areas` PDF/map, separate artifact rather than an independently verified original vector boundary: https://data.ca.gov/@california-energy-commission/balancing-authority-areas
- CAISO 2025 balance-authority map/operations presentation provides contemporary operator context rather than 2020–2025 annual GIS truth: https://www.caiso.com/documents/presentation-california-independent-service-operator-caiso-introduction-for-tribes-nov-06-2025.pdf

## Decision table

| Candidate | Source publisher | Polygon independently verified | Time-vintage verified (2020–25) | Admitted for ERA5/model |
|---|---|---|---|---|
| 2020 HIFLD AZPS/SRP raw | HIFLD/PASDA | authentic source, geometrically valid | no | **NO** |
| HIFLD BPAT/CISO repaired | HIFLD/PASDA | source authentic; correction method disputed | no | **NO** |
| 2024 PUDL EIA861 + Census county-union | PUDL/Census | authentic county union, **not BA exact control** | not a BA polygon | **NO** |
| CEC retired CALISO balancing-authority GIS | CEC | authentic source; two features; one invalid; source lineage unknown | no | **NO** |
| BPA BAA Services website | BPA | operational service definition, not a polygon | no | **NO** |
| DOE facility BA Lookup Tool | DOE | point/ZIP BA attribution, not polygon truth | no | **NO** |

## Highest priority next evidence and tests

A. Request CEC GIS provenance for the **specific retired Balancing Authority layer**: original feature class, whether derived from DHS HIFLD Control Areas and dates, topology repair/edit history, and the original source for CALISO OBJECTID 2. Do **not** equate this with the separate Electric Load Serving Entities (IOU & POU) dataset.

B. Request BPA GIS/BA team or verify from primary archived operator documentation an explicit **BPA balancing authority control-area** polygon with annual validity, rather than BPA transmission territory or marketing footprint.

C. Compare a genuinely independently digitized (operator-approved) CISO/BAA geometry against exact BPAT/CISO repair disagreement areas, ideally county-specific Clackamas and Inyo/Stanislaus/Sacramento/Riverside.

D. Preserve provenance-qualified 2020–25 EIA-930 clock audits and E2 BA-year status independently. No historical regression or future-climate causal result until geographical source admission and hourly multi-cell ERA5 source/time evidence are both passed.

**Fail-closed gates:** source-lineage-independence proved = false; year-specific BA polygons approved = false; HIFLD repairs approved = false; ERA5 exposure weights authorized = false; E3 B2 model training authorized = false.

This report is an evidence ledger only. Manuscript and submission revisions stay local.
