# C2 — CISO 2024 EIA-930 actual demand: independently verified historical artifact

**Date of review:** 2026-11-28  
**Scope:** Real observed EIA-930 demand **D**, CISO, calendar year 2024. **No EIA DF predictions, ERA5 matching, or model skill claims.**

## Recovered actual GitHub Actions artifact

- Run: https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/44427373589
- Run job: `source-retrieval`, completed **success** (observed via GitHub Actions jobs API).
- Artifact: `c2-eia930-CISO-2024-44427373589` (ID `14486655626`), created 2026-11-19, not expired when recovered on 2026-11-28.
- ZIP SHA-256: `41b32b4fd15c31310871b304d455276a18468138d4458928a2910bb1929fdf9a` — verified against Actions artifact metadata.
- Original hour-ending demand CSV: `raw/eia930_CISO_2024_he.csv`, SHA-256 `04b927f1b890e0eb91df89b0db77f59010e0e37c4a63509b2ad34e61e0a8293d` — verified against raw manifest.
- UTC interval-start demand CSV: `utc_start/eia930_CISO_2024_start.csv`, SHA-256 `375403e3fd278280bf8eb4140661f6dc7ab9102fa7111f2489a05c44f3051d9c` — verified against derived manifest.
- Source: `https://api.eia.gov/v2/electricity/rto/region-data/data/`, BA `CISO`, measurement type `D`.

## Executed verification

Independent Python reanalysis of the downloaded ZIP:
1. Verified exact ZIP, original CSV and derived CSV SHA-256 values.
2. Verified 8,785 raw API end-hour rows (including one boundary record outside the derived in-year interval) and 8,784 transformed hourly demand observations covering 2024-01-01 00 UTC through 2024-12-31 23 UTC.
3. For all 8,784 derived records verified `UTC interval-start + 1 hour = original EIA source HE` and exact MW values match the original source row.
4. Verified uniqueness and continuity of every UTC timestamp (no gaps/duplicates) and exactly **366 full 24-hour UTC days**, including leap day.
5. Independently recalculated peak and persistent daily events from the derived *real* observed demand records.

## Real descriptive statistics

| Measure | CISO observed 2024 |
|---|---:|
| Complete UTC hours | **8,784/8,784 (100%)** |
| Complete UTC days | **366/366** |
| Mean hourly observed demand | **25,504.36 MW** |
| Maximum observed hourly demand | **47,571 MW** |
| Hour of maximum (UTC interval start) | **2024-09-06T01:00:00Z** |
| Full-year daily peak P95, nearest rank | **41,418 MW** |
| Days with daily peak >= P95 | **19** |
| Sequences of >=P95 days including singletons | **7** |
| Persistent sequences with >=2 days | **5 events, 17 days** |

High-demand persistent sequences (UTC daily-peak threshold of 41,418 MW):

| UTC start | UTC end | Days | Max daily peak (MW) |
|---|---|---:|---:|
| 2024-07-03 | 2024-07-04 | 2 | 42,598 |
| 2024-07-11 | 2024-07-12 | 2 | 43,602 |
| 2024-07-23 | 2024-07-26 | 4 | 44,727 |
| 2024-08-06 | 2024-08-07 | 2 | 43,106 |
| 2024-09-04 | 2024-09-10 | 7 | 47,571 |

**Method:** Group 24 interval-start UTC hours into each UTC day, daily peak=max 24 demand values. Compute descriptive full-year nearest-rank P95 as sorted daily peak at index `ceil(0.95 * 366)-1`. Count days `>=P95`. A persistent event consists of >=2 consecutive UTC dates in this flagged set. This definition **does not use pre-frozen train-year P95** and therefore is NOT the same event protocol used in the prior 142-day SRP retrospective analysis. The maximum hourly interval start corresponds to **2024-09-05 18:00 PDT**, although it belongs to the *Sept 6 UTC day*.

## Hard limits

- This actual artifact has only `D` actual observations: **no `DF` forecast error, MAE, underforecast fraction or forecast lead-time can be calculated**.
- CISO results do **not** verify SRP's previously reported 142 event days; dates, BA, target and episode definitions differ.
- The 100% hourly demand coverage gate does not prove ERA5 geographic validity, original observation truth, forecast vintage, prediction skill or climate causality.
- EIA may retrospectively revise observations. Archive/run identifiers and hashes are essential for reproducibility.
- Next honest step: retrieve authenticated official D/DF or bulk archive with the same BA/date coverage, verify source, then compute paired operator/Model comparisons only on overlapping event days.
