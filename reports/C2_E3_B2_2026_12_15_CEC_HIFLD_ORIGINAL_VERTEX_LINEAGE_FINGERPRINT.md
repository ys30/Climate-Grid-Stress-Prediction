# C2 E3 B2 — Original CEC–HIFLD CALISO vertex fingerprint audit (2026-12-15)

Source-run evidence: [GitHub Actions #49594908458](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/49594908458) **SUCCESS**.

The independent-source **publisher** claim remains true, but the original *polygon lineage* is unverified. This new experiment compares raw EPSG:4326 polygon vertex positions before `make_valid`, `buffer(0)` or any other topology correction. Four to eight decimal-place comparisons are included to detect near-identical digitization with different coordinate precision.

## Original independent retrievals

- HIFLD original archive SHA256 `426dafdddbc86b73a7aed9ba3c51f66d3598021b289aa9e0ccf4784eb897a088`, CISO ID 2775.
- CEC ArcGIS original CALISO JSON query SHA256 `3070e9c809a93393d750056d561ec5c34ea617b6c6c4a1a5b8cc204a3baf454e`, two source geometries (OBJECTID 2 invalid, OBJECTID 8 valid).
- CEC ArcGIS metadata SHA256 `5d6090071f0201c2d4049399e6bd44f0251d0d9d4972d94cd5acd6457030ea19`.
- CEC source URL: https://services3.arcgis.com/bWPjFyq029ChCGur/arcgis/rest/services/Balancing_Authority/FeatureServer/0

## Observed vertex matches (coordinate rounding only; no topology repair)

| Decimal places | HIFLD unique vertices | CEC unique vertices | Shared vertices | CEC vertices shared | HIFLD vertices shared |
|---|---:|---:|---:|---:|---:|
| 3 | 42,247 | 35,143 | 31,128 | 88.58% | 73.68% |
| 4 | 119,087 | 103,717 | 93,105 | **89.77%** | **78.18%** |
| 5 | 131,031 | 115,288 | 90,184 | 78.22% | 68.83% |
| 6 | 131,100 | 115,529 | 16,427 | 14.22% | 12.53% |
| 7 | 131,127 | 115,529 | 168 | 0.145% | 0.128% |
| 8 | 131,129 | 115,529 | 1 | 0.00087% | 0.00076% |

**Interpretation:** raw polygons share an unusually large fraction of rounded vertices at 4 decimal degrees, despite vastly lower exact fine-precision matches. This is **strong evidence of closely related digitized boundary coordinates or compatible transformation of an underlying common boundary**, not conclusive proof of CEC copying HIFLD or vice versa. It is also possible both rely on common third-party boundary files, or geoprocessing transformations preserve spatial coincidence at rounded precision.

Neither similar shapes (IoU 0.96+ under paired repairs) nor rounded coordinate matches independently establish (i) distinct original cartographic lineage or (ii) the correct historical BA operating boundary. Avoid claiming that CEC provided an independent geometric replication. Treat independent **publishing** and independent **source lineage** separately.

CEC OBJECTID 2 has 115,571 repeated raw coordinates, source topology invalid: `Ring Self-intersection[-120.293330587767 37.3153823794943]`. CEC OBJECTID 8 has four raw coordinates and represents a tiny geometry. HIFLD CISO original geometry remains invalid: `Ring Self-intersection[-116.391103666 33.6416218570001]`.

## Explicit evidence gates

- Original cartographic lineage confirmed: **NO**.
- CEC versus HIFLD original-source independence confirmed: **NO**.
- Year-specific real 2020–2025 CISO/BPAT polygons approved: **NO**.
- ERA5 geography weights allowed: **NO**.
- E3 B2 Ridge/Huber model training allowed: **NO**.

**Next scientifically discriminating evidence:** original CEC feature lineage/metadata from the CEC GIS steward and dated CAISO operator BAA control-area map. For BPAT seek BPA-specific historical BAA geometry rather than power-sales or transmission footprint. The GeoJSON/metadata original bytes and the reproducible raw fingerprint are stored in the successful GitHub Action artifact; no manuscript is committed to GitHub.
