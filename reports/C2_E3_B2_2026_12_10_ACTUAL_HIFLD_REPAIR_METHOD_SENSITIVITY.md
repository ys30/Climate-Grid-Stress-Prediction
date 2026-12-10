# C2 E3 B2 — Genuine HIFLD polygon repair-method sensitivity (numerical evidence, not manuscript)

Date: 2026-12-10. Verified source execution: [GitHub Actions 48639059399](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48639059399).

This document records **observed computations**, not an approval of repairing any historical operational BA polygon or introducing geographical exposure into prediction models.

## Immutable original data used in independent comparison

- National PASDA HIFLD original shapefile ZIP SHA256: `426dafdddbc86b73a7aed9ba3c51f66d3598021b289aa9e0ccf4784eb897a088`.
- Archived 2024 PUDL/Census county-union source GeoJSON SHA256: `81e42abc8d701e79643dad11d3b842d46d23526c0a4137a30135fe587a9e774c`.
- Both HIFLD repair variants are **diagnostic**: polygonal `shapely.make_valid` versus polygonal `buffer(0)`. Areas/intersections are calculated under EPSG:5070.
- HIFLD recorded year is 2020; source verification date 2022-06-03. County unions are built from separate 2024 EIA861 PUDL BA county membership and Census geographic vintage, thus the comparison does **not** measure actual BA boundary change between 2020 and 2024.

## Actual results

| BA | Original HIFLD geometry valid? | make_valid area km² | buffer(0) area km² | Method symmetric difference km² | make_valid vs buffer IoU | HIFLD vs county IoU (make_valid) | HIFLD vs county IoU (buffer) |
|---|---|---:|---:|---:|---:|---:|---:|
| AZPS | yes | 127831.06085 | 127831.06085 | 0 | 1.00000000 | 0.432885488 | 0.432885488 |
| BPAT | **no**, nested shells | 710609.10681 | 715495.55507 | 4886.44826 | 0.99317054 | 0.938082540 | 0.944718417 |
| CISO | **no**, ring self-intersection | 331720.42261 | 344346.25350 | 12625.83089 | 0.96333391 | 0.781864009 | 0.811628559 |
| SRP | yes | 26320.44909 | 26320.44909 | 0 | 1.00000000 | 0.523832763 | 0.523832763 |

## Interpretation and model admission

1. BPAT's two plausible generic geometry repair algorithms differ in **4,886.45 km²** and shift the HIFLD-to-county-source IoU by **+0.006636** (`buffer(0)` minus `make_valid`).
2. CISO's repair choice differs in **12,625.83 km²** and moves source-comparison IoU by **+0.029765**. This is not negligible; unlike AZPS and SRP, CISO has an additional geometric algorithm sensitivity layered on top of source-vintage and county approximation uncertainties.
3. AZPS and SRP are originally valid; the two generic repair transformations do not move their geometries. But their county-based area mismatches remain substantive and are **not** solved by topology operations.
4. The fact that either geometry repair method yields a high IoU does not establish which reconstructed polygon is geographically correct. Neither algorithm has independent operational-boundary truth for 2020–2025.
5. The diagnostic `buffer(0)` operation can discard source features; it is not automatically more scientifically appropriate merely because its spatial IoU with a coarse county-union proxy is higher.
6. Quantifying actual historical weather-exposure uncertainty will require spatially representative multi-grid-hour ERA5 and scientifically justified geographical weighting. No ERA5 or regression result is claimed here.

**All negative gates retained:** historical operational BA geometry approved = false; HIFLD repair approved = false; ERA5 area weights approved = false; E3 B2 model training authorized = false.

Scientific follow-up: distinguish *source footprint mismatch*, *polygon repair uncertainty*, and *exposure weighting uncertainty* explicitly; evaluate repaired polygons independently using source metadata and operator area descriptions before any model-facing ERA5 weighting. Continue keeping manuscript revisions local only.
