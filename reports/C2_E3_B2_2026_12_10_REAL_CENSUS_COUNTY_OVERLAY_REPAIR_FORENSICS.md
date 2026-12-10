# C2 E3 B2 — Real 2024 Census county overlay on HIFLD topology-repair disagreement

**Evidence-only result, 2026-12-10.** [GitHub run 48653745257](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/48653745257) finished **SUCCESS**.

## Original sources checked (SHA256)

- National HIFLD original: `426dafdddbc86b73a7aed9ba3c51f66d3598021b289aa9e0ccf4784eb897a088`.
- 2024 US Census county cartographic original ZIP: `da4051717caec55c75e3748c3608c2a3dbde8d1ff401bbaf4f952e3c3fb63ef1`.
- 2024 PUDL/Census candidate county union GeoJSON: `81e42abc8d701e79643dad11d3b842d46d23526c0a4137a30135fe587a9e774c`.
- Spatial area calculations are equal-area EPSG:5070 and 2024 Census `GEOID` polygon intersections; they are not actual grid-customer allocation or operational BA jurisdiction.

## Real county-level reconciliation

| BA | Repair disagreement km² | Census counties intersecting | County intersection sum km² | Residual km² | 2024 county-union intersects |
|---|---:|---:|---:|---:|---|
| BPAT | 4886.448260 | 8 | 4886.448260 | 0.000000 | 100% |
| CISO | 12625.830894 | 25 | 12625.830895 | -0.000001 | 100% |

All differences in these particular HIFLD source records are **buffer(0)-only** relative to make_valid; make_valid-only area is zero. This observation does not make the buffer choice operationally correct.

### BPAT

- **Clackamas County, Oregon**, FIPS `41005`: 4871.690830 km² of repair disagreement, **99.698%** of BPAT total. This is almost the entirety of Clackamas's 2024 Census geometry (99.907%).
- Whatcom County, Washington, `53073`: 10.318956 km² (0.211% of BPAT total).
- Remaining affected fractions occur across Multnomah, Marion, Hood River, Wasco, Washington, and Yamhill counties, mostly small boundary fragments.
- Consequence: the BPAT difference is predominantly a **whole-county-scale topology interpretation issue**, not merely a sub-kilometer GIS artifact.

### CISO

Largest actual county-level overlaps of the 12,625.830894 km² discrepancy:

| County, California | FIPS | km² | Fraction of total discrepancy |
|---|---|---:|---:|
| Inyo | 06027 | 4764.314983 | 37.735% |
| Stanislaus | 06099 | 2911.369517 | 23.059% |
| Sacramento | 06067 | 2388.436720 | 18.917% |
| Riverside | 06065 | 1241.257149 | 9.831% |
| San Joaquin | 06077 | 563.556636 | 4.463% |

- Top three account for approximately **79.71%** of the disagreement, while top four account for **89.54%**.
- At least **25** Census county polygons intersect the CISO repair disagreement. The spatial interpretation must resolve multiple substantial components rather than focusing only on the original reported self-intersection point.
- All repaired-only discrepancy area intersects the broader 2024 PUDL/Census candidate county union, but this is not proof of historic operational control-area inclusion.

## Scientific decision / no premature admission

HIFLD has reported source year 2020, source dates in 2021 and verification in 2022. The Census and PUDL county-source candidate is 2024. These mismatched vintages are deliberately compared for **source suitability**, not real 2020–2024 boundary changes.

The areas above require external dated operator-boundary and service-territory corroboration. Neither `make_valid` nor `buffer(0)` is authorized for actual ERA5 spatial aggregation, historical E3 B2 Ridge/Huber fitting, or future CMIP6/PyPSA inference. Model admission flags are all **false** in the run evidence.

**Next:** prioritize Clackamas for BPAT and Inyo/Stanislaus/Sacramento/Riverside for CISO in independent operator map checks. Independently sourced service-area polygons may support topology selection after provenance and time-vintage review; simple point anchors or high IoU against a county-union proxy cannot.
