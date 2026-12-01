# C2 E2 — Verified manuscript Table 1 (retrospective descriptive analysis)

**Frozen original cohort:** 51 extreme-load event BA-days in 14 original episodes across CISO, AZPS, and BPAT. Controls are original-source-qualified 2023 EIA D/DF days. Source-provenance-checked candidate A/B/C ERA5 temperatures cover 408 unique UTC dates from 59 original archives.

**Reference scenario:** same weekday, same BA, historical observed peak load within 10%, same or adjacent calendar month, daily mean candidate ERA5 temperature within 2 °C; historical controls assigned one-to-one. Candidate geographical masks A/B/C are **not approved as actual BA operational geographies**.

| BA | Spatial proxy | Matched event BA-days | Day-weighted event−control APE (pp) | Equal-episode APE contrast (pp) | Conditional episode-bootstrap exploratory 95% interval (pp) | LOO sign reversals / episodes |
|---|---|---:|---:|---:|---|---:|
| CISO | A | 5/17 | +1.918 | +0.927 | [−3.470, +4.960] | 1/5 |
| CISO | B | 6/17 | +0.995 | +1.148 | [−2.794, +5.267] | 1/5 |
| CISO | C | 6/17 | +0.706 | −0.329 | [−2.930, +2.926] | 1/5 |
| AZPS | A | 16/16 | −0.102 | −0.032 | [−0.778, +0.738] | 2/5 |
| AZPS | B | 16/16 | −0.102 | −0.032 | [−0.778, +0.738] | 2/5 |
| AZPS | C | 16/16 | −0.102 | −0.032 | [−0.778, +0.714] | 2/5 |
| BPAT | A | 9/18 | +0.060 | −0.095 | [−1.761, +1.152] | 2/4 |
| BPAT | B | 10/18 | −0.309 | −0.537 | [−2.012, +0.436] | 1/4 |
| BPAT | C | 11/18 | +0.553 | +0.532 | [−0.026, +1.178] | 0/4 |

*APE* is the archived EIA D/DF absolute percentage error. Contrasts use event-day APE minus matched historical control-day APE, in percentage points (pp). Day-weighted contrasts and episode-equal contrasts are **different estimands**.

**Interpretation and limitations.** All nine exploratory conditional intervals include zero. Cluster resampling preserves the original event units but **keeps historical matching fixed** and thus ignores matching-selection uncertainty. Each BA contributes only four or five original event episodes. The LOO sensitivity holds the original selected pairs fixed and is not independently replicated inference. No claim of historical EIA forecast first-issue-time verification, approved BA geographic geometry, prospective forecast improvement, climate attribution, or model-training admission is made.

**Original source/verification chain:**

- [408-date, 59-archive genuine ERA5 source audit and merge](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46560989145)
- [Original 51-event and 2023 historical control A/B/C full matching](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46562467526)
- [Original matched APE and common-event exposure sensitivity](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46567644472)
- [14-original-episode conditional bootstrap](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46569462291)
- [Real 252 original-episode leave-one-out checks](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46707232392)
- [Source-verified regional/primary-window LOO summary](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46713085449)
- [Source cross-validated manuscript Table 1 generation](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46715342815), original artifact `15524271535`

The table values reproduce the archived main-table generation job output. The programmatic generator is `scripts/c2_e2_main_table_from_verified_artifacts.py`; the source-pin checks are part of `.github/workflows/c2-e2-source-verified-manuscript-main-table.yml`.
