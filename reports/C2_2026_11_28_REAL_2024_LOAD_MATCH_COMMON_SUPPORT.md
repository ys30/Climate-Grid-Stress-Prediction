# C2 E2 — Actual-peak-demand matching and common-support diagnosis, real 2024 EIA D/DF

**Executed 2026-11-28 local** from two *SHA-pinned original successful GitHub Actions ZIPs* for CISO, AZPS, BPAT. Reuses the independently validated data source and observed-D persistent-event classifier in [2024 month-reference audit](C2_2026_11_28_REAL_2024_MONTH_REFERENCE_EPISODE_BOOTSTRAP.md). This is an additional independent local reproduction, **not a claimed GitHub Actions run**.

## Design: strict 1:1 within-month matched controls

- Full observed 2024 UTC-hourly D for 366 days, matched to originally reported EIA historical DF. Original archived 2024 in-sample BA-specific P95, >=2 consecutive UTC-day persistent events: **CISO 5/17 days, AZPS 5/16, BPAT 4/18**. SRP source lacks complete observed-D days and is excluded.
- Each original event day must be paired to an **otherwise eligible complete 24h D/DF non-event day in the same BA and calendar month**, chosen greedily by *smallest absolute relative observed actual daily-peak gap*. Event dates processed chronologically. **Without replacement within BA and each tolerance case:** a non-event day cannot serve as control twice. Report calipers **5%, 10%, and 20%** of the original observed event peak.
- Predeclared descriptive outcome: `APE=100*|max(DF)-max(D)|/max(D)`. Paired signed APE difference = `APE_event - APE_matched_control`, percentage points. For every original event date, record matching status, nearest available peak gap, actual peak, observed date, and paired APE. **Unmatched dates are never dropped from original event denominators**.
- To avoid overclaiming independent days, equal-original-episode contrasts and 10,000-draw whole-event bootstrap intervals are reported **only for original episodes with every date matched**. Two or more complete episodes are needed even to show an exploratory interval; 4–5 actual clusters are far too few for dependable nominal coverage.
- The 2024 P95 event is **in-year retrospective** and was defined using actual demand, which is itself the matching variable. This analysis is *common-support/descriptive sensitivity only*: matching on demand does not identify causal effects of episode persistence and can introduce selection effects. Original issue-time vintage of `DF` not independently attested. Weather and weekdays not matched. Greedy matching order could change the pair selections.

## Real source and quality provenance

| Original data | Successful GitHub run | Source ZIP SHA-256 |
|---|---|---|
| CISO 2024 D and DF | [46214863954](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46214863954) | `bd300b907d061bda863c5e2da0b24c653eae7e4de214a656f6aab71f81379d4b` |
| AZPS/BPAT 2024 D and DF | [46217893153](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46217893153) | `e38e2a0ea98b30f7f4da755d13b8ffb4b5dc8754bad71e7197143457172bf0a5` |

The independent matching program re-executes the original source ZIP SHA checks, reads verified scored daily D/DF, reconstructs complete 366-day D actual peaks from original EIA hourly-ending source records, and confirms actual daily peaks agree with the score. **Five local regression tests passed**: original event counts, 1:1 no-reuse and caliper compliance, monotonic coverage under relaxed calipers, deterministic event-bootstrap draws, source-ZIP corruption rejection.

## Main actual results: common support first

| BA | Caliper | Original event days | Matched event days | Fully covered original episodes | Mean matched absolute peak gap | Matched-day APE difference (pp) |
|---|---:|---:|---:|---:|---:|---:|
| CISO | **5%** | 17 | **5** | 1/5 | 2.97% | −1.38 |
| CISO | **10%** | 17 | **8** | 3/5 | 4.47% | −0.23 |
| CISO | **20%** | 17 | **14** | 4/5 | 8.48% | −0.91 |
| AZPS | **5%** | 16 | **11** | 1/5 | 3.20% | −1.13 |
| AZPS | **10%** | 16 | **16** | 5/5 | 4.22% | −0.60 |
| AZPS | **20%** | 16 | **16** | 5/5 | 4.22% | −0.60 |
| BPAT | **5%** | 18 | **9** | 2/4 | 3.00% | −0.11 |
| BPAT | **10%** | 18 | **12** | 3/4 | 4.15% | +0.33 |
| BPAT | **20%** | 18 | **15** | 3/4 | 7.01% | +0.71 |

**Scientific conclusion: the highest-value finding is failure of overlap.** At a fairly generous ±10% matched-demand tolerance, **9/17 CISO event days** and **6/18 BPAT event days** cannot obtain a unique same-month non-event control. Expanding to ±20% allows comparison of more dates at cost of **large residual peak mismatches**. AZPS has full 16/16 matched support at 10%; its apparent effect on the **matched selected pairs** is −0.60 pp (not a population or causal effect). A 5%-tolerance CISO day difference −1.38 pp only describes **5 selected matched dates**, not the original 17 extreme days.

### Strict complete-original-episode uncertainty at 10%

| BA | Fully matched original episodes | Equal-complete-episode contrast (pp) | Exploratory 95% whole-episode bootstrap (pp) |
|---|---:|---:|---|
| CISO | **3/5** | **−0.014** | [−4.093, +3.727] |
| AZPS | **5/5** | **−0.135** | [−1.356, +1.380] |
| BPAT | **3/4** | **+0.073** | [−1.343, +1.137] |

Intervals spanning zero do **not** prove an absence of effect. Unlike the previous same-month all-control analysis, the matched-day contrast uses **only matched event days** and can change sample composition as calipers change. Report this alongside unchanged raw event cohort sizes, NOT as a replacement estimate.

**Particularly fragile episodes at 10%:** CISO July 23–26 has **1/4** days matched and Sept 4–10 **1/7**; BPAT January 11–19 has **3/9**. These are exactly the long events of greatest scientific interest. Consequently, the effect of persistence *conditional on observed peak magnitude* is **not empirically identifiable in the current 2024 same-month, unique-control design** without extrapolating beyond available support.

## Artifacts, test status and next steps

This run produced `ba_caliper_summary.csv` (9 BA × caliper rows), `episode_match_coverage.csv` (42 episode × caliper rows), `matched_event_days.csv` (153 original event-date × caliper rows, including unmatched), method JSON, tested pure-Python matching script and five tests. The downloadable archive retains both original GitHub Actions source ZIPs, exact SHA-pinned previous source loader, and original unmodified 2024 month-reference results. The new source and results were independently executed locally; **this GitHub report is not evidence of a new Actions execution**.

For publication-grade analysis: (1) expand event and comparison pools across **multiple verified years**, preserving BA/year/calendar season and temporal ordering; (2) pre-freeze event thresholds on distinct prior-year training data with explicit observed-D missingness policy; (3) test alternative caliper levels and **optimal/min-cost 1:1 matching** instead of greedy; (4) match weekdays and model observed weather information and demand level with transparency about their role; (5) use **episode-level** inferential designs with enough full episodes and account for forecast issue-time revision.
