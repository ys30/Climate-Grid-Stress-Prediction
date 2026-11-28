# C2: CISO 2024 authentic EIA-930 demand persistence — quantile sensitivity (2026-11-28)

## Authentic recovered data and explicit limits

Independently recovered **real** EIA API hourly actual-demand `D` via successful GitHub Actions [run 44427373589](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/44427373589), artifact `14486655626`, ZIP SHA-256 `41b32b4fd15c31310871b304d455276a18468138d4458928a2910bb1929fdf9a`. After source-HE to UTC-interval-start conversion, **8,784/8,784 distinct continuous hourly records, 366 complete UTC days**. Derived raw-data SHA-256: `375403e3fd278280bf8eb4140661f6dc7ab9102fa7111f2489a05c44f3051d9c`. See [the underlying full real-source audit](C2_2026_11_28_CISO_2024_REAL_EIA930_DEMAND_ARTIFACT_AUDIT.md).

Executed a new independently reproducible Python sensitivity calculation on the 366 *actual* daily maximum demands. For each q in 0.90, 0.925, 0.95, 0.975, 0.99, use nearest-rank order statistic at `ceil(q * 366)` (1-based), classify days with peak **>=** that threshold; merge only **consecutive UTC dates** into runs; a persistent run has >=2 days. Thresholds are estimated using all of 2024 and **are descriptive/in-sample**, not pre-frozen earlier training-year predictive event definitions.

| Percentile | Daily peak cutoff MW | High days | Runs including singletons | Persistent runs >=2 days | Days in persistent runs | Longest run |
|---|---:|---:|---:|---:|---:|---:|
| P90 | 39,279 | 38 | 12 | 9 | 35 | 7 days |
| P92.5 | 39,943 | 28 | 11 | 6 | 23 | 7 days |
| **P95** | **41,418** | **19** | **7** | **5** | **17** | **7 days** |
| P97.5 | 43,417 | 10 | 4 | 4 | 10 | 3 days |
| P99 | 45,112 | 4 | 2 | 1 | 3 | 3 days |

### Event-identity implications

At **P90 / P92.5 / P95**, the September **4–10 UTC** high-demand episode persists as a contiguous **7-day event**. At **P97.5**, the same broader September episode fragments into September 5–7 (3d) and September 9–10 (2d); at **P99**, only the three-day September 5–7 run remains persistent. Thus the exact number, length and segmentation of high-load episodes **depend on threshold**. The study should pre-register a primary train-year threshold and show these sensitivity curves, not select q post hoc for a desired result.

### Source versus inference boundaries

- **Official D observations only**; this run does **not** include `DF`, verified issue-time forecasts, weather inputs or model predictions. Never interpret these thresholds as historical forecast skill.
- The threshold is estimated from the same full 2024 year it describes; the historical C2 multi-year 142-day SRP frozen event design is separate.
- The calendar definition uses **UTC interval-start dates**, not California local dates; local dates around daylight-saving boundaries may have 23 or 25 hours. Sept 6 01:00 UTC maximum corresponds to Sept 5 18:00 PDT.
- Real 2024 source artifact verified; output is descriptive **within one CISO year**, without causal or projected-climate generalization.

### Reproducibility

The executed `threshold_sensitivity.py` script and `CISO_2024_quantile_threshold_summary.csv` / `CISO_2024_quantile_events.csv` tables, together with full actual source artifact, are included in the downloadable ChatGPT analysis ZIP assembled in this turn. The script validates 366 continuous complete daily records, the source manifest hash, and asserts exact replication of prior P95 results.
