# C2 E2 real 2024 four-BA EIA D/DF reconciliation and three-BA extreme episode comparison

**Verified 2026-11-28 US Mountain / GitHub UTC date 2026-11-29.** Results below were independently re-derived from **actual source ZIP archives downloaded from completed successful GitHub Actions runs**, not copied from unrelated external benchmarks.

## Successful workflow evidence

| Source | Official EIA workflow run | Original artifact | Original artifact ZIP SHA-256 | EIA source CSV SHA-256 |
|---|---|---|---|---|
| CISO 2024 | [46214863954](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46214863954) | `c2-ciso-2024-original-eia930-df`, ID `15291715914` | `bd300b907d061bda863c5e2da0b24c653eae7e4de214a656f6aab71f81379d4b` | `995da47fa9ef68ee0e8ca955de77e526472450528d942d934760df36bdb1fe0d` |
| SRP, AZPS, BPAT 2024 | [46217893153](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46217893153) | `c2-2024-real-eia930-three-ba-df`, ID `15292129405` | `e38e2a0ea98b30f7f4da755d13b8ffb4b5dc8754bad71e7197143457172bf0a5` | `0831ea7b90409ec1b46bd1f3b552f7ee83ccb12c1fcc6c078490da02441dbf08` |

All three-BA workflow tasks (collection, **36 BA-month EIA reported API total reconciliations**, source SHA verification, strict complete 24h UTC day scoring, per-BA minimum >=350 scored-day admission and artifact upload) succeeded. Downloaded ZIP hash independently matched GitHub's digest, and the internal source CSV byte hash matched its acquisition manifest and `integrity.json` `passed=true`; 52,656 source rows. The earlier CISO workflow independently succeeded. [Fixed test-dependency CI run 46217878952](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46217878952) also completed success, resolving the earlier `duckdb` and `pyarrow` import failures.

## Independently recomputed calendar-year 2024 operator errors

Only **24 positive D/DF hourly pairs on the same UTC interval-start date** admit a day for scoring. Negative = operator forecast **underestimate**; positive = **overestimate**. Define `e_d=max_h(DF_h)-max_h(D_h)`; *actual-peak-hour error* is `DF_{argmax D_h}-max_h(D_h)` and is a distinct metric.

| BA | Complete D/DF days | Day-maximum MAE (MW) | Mean signed peak error (MW) | Underestimate days (%) | Mean daily-max absolute percentage error (%) | Actual-peak-hour underforecast (%) |
|---|---:|---:|---:|---:|---:|---:|
| **CISO** | **363/366** | **690.10** | **+142.04** | **48.48** | **2.16** | **69.97** |
| **SRP** | **360/366** | **160.86** | **−119.79** | **77.78** | **3.03** | **82.50** |
| **AZPS** | **366/366** | **156.35** | **−56.73** | **51.09** | **2.54** | **67.21** |
| **BPAT** | **366/366** | **143.72** | **−18.22** | **54.92** | **1.88** | **62.84** |

*Percent MAE* is the mean across matched days of `abs(e_d)/max(D_d)`, not the average MW error divided by an aggregate peak. Using it avoids unqualified direct comparison of MW errors across BAs of very different demand sizes.

**SRP D-only limitation discovered during independent hourly source audit:** It has **362 complete actual-D days**, but only **360 complete D/DF paired days**. The six excluded paired dates are **March 12–17 UTC**, with paired-hour counts **7, 0, 17, 7, 0, 17**, respectively. SRP **D and DF missingness occur on different hours/dates** within March; consequently an unbiased full-year observed-D P95 event threshold cannot be frozen from this retrieved source without a source-completion decision. We report SRP annual forecast error on its verified 360-day paired cohort, but **do not assert a SRP full-calendar-year persistent-event classification from partial observed D**.

## Three BAs with 366 complete observed-D dates: retrospective P95 events

For **CISO, AZPS and BPAT only**, the independent source contains every actual **D** hour for 2024. Calculate **each BA's own** full-year nearest-rank daily-maximum P95 on 366 actual daily peaks, mark days `>=` P95, then join consecutive UTC dates into >=2-day episodes. All resulting event days have complete D/DF paired observations and are verified against original-D daily peaks. **This threshold is in-year and descriptive, not an out-of-sample event definition.**

| BA | In-year P95 (MW) | Persistent episodes | Episode days | Matched episode days | Event day-max MAE (MW) | Non-event day-max MAE (MW) | Event mean signed error (MW) |
|---|---:|---:|---:|---:|---:|---:|---:|
| CISO | 41,418 | 5 | 17 | 17 | **1,599.18** | 645.43 | **+1,225.18** |
| AZPS | 7,810 | 5 | 16 | 16 | **149.31** | 156.67 | **−53.31** |
| BPAT | 9,133 | 4 | 18 | 18 | **214.50** | 140.05 | **+76.39** |

### Episode seasonal diversity

- **CISO**: Five events (July 3–4, 11–12, 23–26; Aug 6–7; Sept 4–10 UTC), including July 23–26 with all four daily peak forecasts underestimated, and Sept 4–10 with all seven daily maxima overestimated.
- **AZPS**: Five fully paired events (July 6–12, July 20–21, July 24–25, Aug 3–5, Sept 5–6 UTC), **16 days**. Its event MAE (149 MW) is **not larger** than non-event MAE (157 MW) on the 2024 reported historical DF cohort.
- **BPAT**: Four fully paired events (Jan 11–19, Mar 6–7, July 9–10, Dec 2–6 UTC), **18 days**, including a **9-day January episode**. Its event MAE (215 MW) is larger than the non-event MAE (140 MW).

Thus the earlier emerging claim *"persistent demand episodes always have larger operator forecast error"* is **not supported by every BA**, even before weather and seasonal controls. Also high observed-load days need not mean meteorologically extreme events: weather-day classifications and externally frozen thresholds remain future analyses.

## Source integrity and limitations

- CISO source: 17,519 original EIA API D/DF records; its independent previous D-only archive had 8,784/8,784 exact matching actual D hours. CISO excluded Nov 2–4 UTC due to incomplete DF. 
- Three-BA source: 52,656 official EIA API source rows; source SHA and all 36 EIA-reported monthly totals verified; 1,092 complete paired BA-days.
- Cross-BA absolute MAE in MW cannot be interpreted as relative forecast difficulty without BA-level scale adjustment and weather/seasonal controls.
- `DF` is historical reported day-ahead forecast, **not independently attested original issue-time vintage**. EIA could revise.
- Each BA's 2024 descriptive P95 uses that same 2024 outcome year, so it is not the prospectively frozen C2 event threshold. No causal inference on climate change, weather, or event persistence; 14 episodes across three BAs are small and dependent.
- SRP full-year D has **4 incomplete D-only dates**, and **6 D/DF unscored days**. Its observed-event analysis is deliberately withheld, rather than silently treating incomplete observed daily maxima as legitimate historical extremes.
- This repo report summarizes independent executed reanalysis archived separately for download: original Actions ZIPs, `independent_four_ba_audit.py`, CSVs for annual comparison / all persistent episodes / all episode-days, exact SHA and exclusion log.

**Next publication-grade priorities:** independently source-complete SRP March 2024 actual D; freeze training-year event thresholds rather than evaluation-year quantiles; expand years; compare matched season/peak magnitude/weather; episode-cluster bootstrap uncertainty and alternative peak-hour metric.
