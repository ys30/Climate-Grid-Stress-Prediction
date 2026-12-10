# C2 E3 B2 — Actual locations of HIFLD topology-repair disagreement (evidence only)

Date: 2026-12-10. Original-source run: [Actions #48640136824](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48640136824) (completed SUCCESS).

This report is a **source-level geometry diagnostic, not manuscript prose**, not an independent approval of historical BA operational limits, and not a model input.

## Source provenance

- Actual original nationwide PASDA HIFLD Control Areas ZIP SHA256: `426dafdddbc86b73a7aed9ba3c51f66d3598021b289aa9e0ccf4784eb897a088`.
- Actual archived 2024 PUDL/Census county-union candidate GeoJSON SHA256: `81e42abc8d701e79643dad11d3b842d46d23526c0a4137a30135fe587a9e774c`.
- EPSG:5070 equal-area projected areas. Diagnostic coordinates are interior representative points in WGS84 and **are not exact administrative boundaries**.
- Two polygonal exploratory repaired variants: `shapely.make_valid` vs `buffer(0)`. No repair approved for scientific modeling.

## Directly verified source geometry differences

| BA | Repair symmetric difference km² | make_valid-only km² | buffer(0)-only km² | County candidate outside make_valid km² |
|---|---:|---:|---:|---:|
| AZPS | 0 | 0 | 0 | 167422.1052 |
| BPAT | 4886.4483 | 0 | 4886.4483 | 25759.0284 |
| CISO | 12625.8309 | 0 | 12625.8309 | 92469.7987 |
| SRP | 0 | 0 | 0 | 23916.4524 |

The `buffer(0)` version contains additional polygonal area relative to `make_valid` for both invalid source records. This is a computational relation between algorithms, **not** evidence that the larger result is geographically correct.

**BPAT disagreement location:** two polygon components: 4876.1293 km² with interior representative point (longitude -122.20312, latitude 45.17094), and 10.3190 km² with point (-122.76133, 48.97443). The larger component accounts for 99.79% of the BPAT method difference.

**CISO disagreement location:** 12625.8309 km² total. Largest component 4764.9039 km² centered by interior point (-118.17924, 36.80415); second largest 3769.8423 km² near (-120.90515, 37.71531). These two components together account for about 67.6% of the method difference. The remainder is distributed across additional components recorded in the machine-readable evidence artifact.

The original 2024 county-union proxy substantially exceeds the exploratory make_valid HIFLD geometry for AZPS, CISO and SRP; this is descriptive, not proof the source is incorrect: EIA-861 county memberships are county-level associations, not exact operational control polygons.

## Explicit scientific decision

- Original HIFLD record YEAR=2020, verified in 2022; PUDL/Census candidate YEAR=2024. They do not provide an appropriate temporal pair to infer actual 2020→2024 border changes.
- BPAT/CISO invalid shape repair requires external geographic/operational validation. No automatic choice based on source-to-source IoU.
- No HIFLD repair accepted; no full-year multi-cell ERA5 area weights approved; no E3 B2 Ridge/Huber training authorized.
- Next scientific target: inspect the exact disagreement components against independently dated operator/service territory evidence, then test bounded weather-exposure sensitivity on genuine multi-grid ERA5 hours **as exploratory only** and distinguish operator BA vs EIA861 county membership.

Analysis remains on GitHub; manuscript revisions remain local-only.
