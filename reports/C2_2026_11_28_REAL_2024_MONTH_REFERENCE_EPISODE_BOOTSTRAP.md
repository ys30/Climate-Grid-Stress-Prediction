# C2 E2 — 2024 seasonal-reference comparison and episode-cluster uncertainty (real EIA D/DF)

**Completed:** 2026-11-28 Mountain / 2026-11-29 UTC. **Status:** independent local real-data reanalysis completed; committed here as a *results report*, not falsely represented as a new GitHub Actions run.

## Genuine inputs and provenance

Recomputed from two independently verified **original real-data 2024 GitHub Actions artifacts**:

- CISO run [46214863954](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46214863954), archived ZIP SHA-256 `bd300b907d061bda863c5e2da0b24c653eae7e4de214a656f6aab71f81379d4b`.
- AZPS/BPAT source from run [46217893153](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46217893153), archived ZIP SHA-256 `e38e2a0ea98b30f7f4da755d13b8ffb4b5dc8754bad71e7197143457172bf0a5`.

The independent Python replication script recomputed each BA's **full 366 × 24 positive actual-D observations** from the **original EIA hourly-ending CSV**; confirmed that these observed daily peaks exactly equal the D values used by the separately archived forecast daily score; and recreated the original 2024 *within-year* descriptive P95 event episodes: CISO 5/17 days, AZPS 5/16 days, BPAT 4/18 days. **51 event days / 14 full events**, no DF-driven redefining of episodes. SRP is excluded because its 2024 actual D itself is missing days.

## Method and estimands

`e_d = max_h(DF_{dh}) - max_h(D_{dh})`. The primary **scale-normalized** absolute percentage peak error is `APE_d = 100|e_d| / max_h(D_{dh})`. Every event day is compared with the **arithmetic mean APE of all complete D/DF non-event dates within the identical BA and calendar month**. These controls are not load- or temperature-matched, and the event status is chosen using evaluation-year actual demand; **descriptive association only, no causal or prospective inference**.

Two different quantities are preserved:
- **Day-weighted** event-minus-calendar-month-reference APE contrast: each of the original 51 event days gets equal weight (within its BA).
- **Equal-episode** contrast: take each original consecutive event's mean day contrast, then average original **whole events**, rather than giving the longest event the most influence. For uncertainty, a fixed-seed **10,000-draw nonparametric episode resampling** repeats *whole original episode contrasts with replacement within BA* and reports empirical 2.5/97.5 percentiles. Only 4–5 episodes per BA: intervals should be treated as unstable **exploratory cluster-bootstrap intervals**, not publication-grade coverage guarantees.

## Actual 2024 outputs (percentage points)

| BA | Original event episodes/days | Event-day mean APE | Same-month non-event reference mean APE (event-day month weights) | Day-weighted contrast (pp) | **Equal-episode contrast (pp)** | Episode bootstrap 95% descriptive interval (pp) | Event-day peaks above same-month control peaks |
|---|---|---:|---:|---:|---:|---|---:|
| CISO | 5 / 17 | **3.671%** | **3.773%** | **−0.102** | **+0.266** | **[−1.123, +1.536]** | **+24.7%** |
| AZPS | 5 / 16 | **1.882%** | **2.042%** | **−0.160** | **+0.301** | **[−0.908, +1.685]** | **+9.4%** |
| BPAT | 4 / 18 | **2.149%** | **1.674%** | **+0.476** | **−0.053** | **[−0.933, +0.827]** | **+21.9%** |

**Important result:** Every episode-bootstrap descriptive interval spans zero. In addition, **day weighting vs episode weighting reverses the point-estimate sign** in CISO/AZPS and BPAT: the longest episodes strongly influence day-weighted comparisons. No BA supplies robust evidence for a uniform event-induced APE increase. **Do not claim insignificance equivalence**, lack of power is severe; the intervals are based on 4–5 actual clusters, not 17–18 independent event dates.

**Important confounding diagnostic:** Even after matching BA and calendar month, actual observed event-day peak demand is substantially higher than reference-day peak demand (+9–25% on average across these BAs). Thus month adjustment **does not identify the effect of persistence conditional on demand level**. The next analysis should explicitly match demand magnitude and weather where common support exists and transparently drop/report non-overlapping extreme peaks. Other design issues: historical EIA-reported DF is not an independently verified original issue-time forecast vintage; in-2024 P95 is retrospective; no causal climate/weather attribution or PyPSA feedback has been estimated.

## Reproduction

This chat produced an independently executed ZIP `C2_E2_2024_MonthMatched_Episode_Bootstrap_Independent.zip` (SHA-256 `ee5ffd970b526739285782fcce2e533aa64717fd9ce5e63e2023eae3d5d3512b`) containing **both original hashed GitHub Actions archive ZIPs**, standard-Python analysis code `c2_2024_event_month_audit.py`, three local regression tests `test_c2_2024_month_event_stats.py`, and all three tables (`ba_summary.csv`, `episode_comparisons.csv`, `event_day_controls.csv`). The code was executed successfully and **3/3 local tests passed**, including real event-cohort count, bootstrap deterministic seed, and source ZIP tamper rejection. This is independently reproducible but is not a CI result for an uploaded script.
