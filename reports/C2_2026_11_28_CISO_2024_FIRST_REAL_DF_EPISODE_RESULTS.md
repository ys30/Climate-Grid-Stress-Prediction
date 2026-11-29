# C2 E2: First independently rechecked real 2024 CISO EIA-930 D/DF episode result

**Completed 2026-11-28 (US Mountain time; GitHub UTC date 2026-11-29).** This report records **real** historical EIA-930 reported operator day-ahead forecast `DF`, not synthetic fixture results or externally quoted scorecard numbers.

## Verified source and successful GitHub execution

- [Successful workflow run 46214863954](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46214863954), `full-year-ciso-df` job completed success; its network acquisition, source integrity, scoring, 350-day annual admission, pinned observed-D recovery, and event admission steps **all** completed successfully.
- [Actions artifact](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46214863954), name `c2-ciso-2024-original-eia930-df`, artifact ID **15291715914**. Downloaded full ZIP **SHA-256**: `bd300b907d061bda863c5e2da0b24c653eae7e4de214a656f6aab71f81379d4b`; this matches the GitHub artifact digest.
- New EIA API hourly source `source/eia930_D_DF_hourly.csv` SHA-256 `995da47fa9ef68ee0e8ca955de77e526472450528d942d934760df36bdb1fe0d`, matching source manifest; **17,519** records: **8,784 D** and **8,735 DF**. All **12** source-month EIA-reported page totals reconcile, and `source/integrity.json` reports `passed=true`, no issues.
- Independent archived CISO D reference `archived_d/utc_start/eia930_CISO_2024_start.csv` SHA-256 `375403e3fd278280bf8eb4140661f6dc7ab9102fa7111f2489a05c44f3051d9c`. Independently rejoined source D against this earlier archived 2024 actual D by **original UTC hour-ending**: **8,784/8,784 time keys and MW values identical**. No observed-D changes or missing hours.
- Reported DF has **49 fewer hourly records** than the 8,784 actual-D hours. The independent strict 24h pair scoring produced **363 full days / 366**; exclusions: **2024-11-02 (7 paired hours), 2024-11-03 (0), and 2024-11-04 (16)**. These have no overlap with the separately archived persistent event dates. The **363-day outcome is consistent with, but independently calculated from**, an external 2024 scorecard.

## Define the two metrics distinctly

1. **Daily maximum difference** = `max_h DF_h - max_h D_h`; this compares daily maxima even if they occur at different hours.
2. **At observed peak hour** = `DF_{argmax_h D_h} - max_h D_h`; operationally relevant error at the hour of actual maximum demand. The two signed statistics can have **different signs**.

Sign convention: **negative** = underforecast; **positive** = overforecast. Report 2024 *UTC interval-start days* with 24 complete D/DF pairs. Historic EIA DF may have been revised after first issue; **original issued forecast vintage remains unauthenticated**.

## Recomputed actual 2024 annual / event / season comparison

| Cohort | Valid days | Daily-max MAE MW | Daily-max signed mean MW | Daily-max underforecast fraction | Actual-peak-hour MAE MW | Actual-peak-hour underforecast fraction |
|---|---:|---:|---:|---:|---:|---:|
| **All scored 2024** | **363** | **690.10** | **+142.04** | **48.48% (176/363)** | **1,027.69** | **69.97% (254/363)** |
| **Persistent observed P95 events** | **17** | **1,599.18** | **+1,225.18** | **23.53% (4/17)** | **1,266.71** | **29.41% (5/17)** |
| **All other scored days** | **346** | **645.43** | **+88.82** | **49.71% (172/346)** | **1,015.95** | **71.97% (249/346)** |
| **July–September non-event days** | **75** | **1,209.00** | **+821.00** | **26.67% (20/75)** | **1,170.09** | **44.00% (33/75)** |
| **September 4–10 event** | **7** | **1,686.71** | **+1,686.71** | **0% (0/7)** | **1,429.29** | **14.29% (1/7)** |

The observed extreme-event daily-max MAE of **1,599 MW** is **2.48×** non-event all-year MAE but only **1.32×** July–September non-event MAE. The seasonal comparison is descriptive, NOT sufficient control for temperature, event selection, demand level or serial dependence.

## Five actual observed-D persistent high-load episodes

The observed event cohort was defined from the **separately SHA-verified full-year 2024 D-only series**, using an **in-year retrospective daily-peak P95 = 41,418 MW** and runs of >=2 consecutive UTC dates. Every episode was covered by real D/DF, and its archived actual peak matched the newly collected D exactly (0 MW source-revision differences).

| UTC episode | Days | Daily-max signed mean (MW) | Daily-max MAE (MW) | Underforecast days (daily maxima) |
|---|---:|---:|---:|---:|
| Jul 3–4 | 2 | **+2,612.00** | 2,612.00 | 0 |
| Jul 11–12 | 2 | **+1,869.50** | 1,869.50 | 0 |
| Jul 23–26 | 4 | **−794.75** | 794.75 | 4 |
| Aug 6–7 | 2 | **+1,618.50** | 1,618.50 | 0 |
| Sep 4–10 | 7 | **+1,686.71** | 1,686.71 | 0 |

The fact that **four of five episode-level mean daily-max errors are positive, while one July four-day episode is wholly negative**, is inconsistent with any blanket assertion of systematic underforecast on every persistent high-demand episode. At observed peak hour the sign and magnitude can differ: e.g. Sept 4 has daily-max overforecast +2,120 MW but actual-peak-hour underforecast −1,017 MW.

## Reproducibility and study limits

The original complete GitHub artifact plus an independently executed `independent_audit.py`, validated day and episode CSVs, and machine-readable source/hash/metric report were packaged in this chat's downloadable evidence ZIP. The independent script checked byte hashes, **all 8,784 observed-hour values and timestamps**, 17,519 official API source rows, 363 complete scoring days, precisely three excluded days, all 17 event joins, metric identity and means.

**No forward forecast or climate causality claims:** EIA historical reported `DF` has **no independently verified issue-time vintage**; weather forecast information, ERA5/CMIP6 shifts, and PyPSA model feedback are **not** included. The extreme-day threshold is **estimated in the 2024 evaluation year**, not the frozen 2010–2023 training threshold in the C2 prospective design. The sample comprises only **five event episodes**, with strong within-episode dependence; event-level uncertainty and season/peak-demand matched comparisons are necessary before publication-grade inference. This is the **first genuinely real-data CISO episode × reported DF descriptive result** for C2, not final hypothesis testing or multi-BA generalization.
