# C2 E2: source-verified 39-common-label UTC versus BA-local physical-hour sensitivity

**Frozen source provenance:** [successful genuine-original EIA-930 workflow #47555051571](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47555051571) (2026-12-05, commit `b31dddd6dd7313723b8201ec9d16d565c3e97100`). Original results artifact `15946384682`, workflow job `145783265886`; empirical manuscript table is emitted by `scripts/c2_e2_real_physical_hour_manuscript_table.py` from `UTC_local_common_39_events_original_hourly_window_intersection.csv`. Both original D/DF source extraction and strict 39-roster / peak / APE reproduction checks passed. This report reproduces *actual job stdout*, not synthetic fixtures or expected results.

## Reproduced BA-level results

| BA | Shared BA/date labels | Mean physically identical source hours | Range | Different observed peak MW | Disjoint observed peak-hour timestamp sets | Mean local − UTC archived peak APE (pp) |
|---|---:|---:|---:|---:|---:|---:|
| CISO | 12 | 17.000 | 17–17 | 12 | 12 | −0.534 |
| AZPS | 10 | 17.000 | 17–17 | 10 | 10 | +0.795 |
| BPAT | 17 | 16.059 | 16–17 | 7 | 7 | −0.012 |
| **Total** | **39** | **Not pooled** | — | **29** | **29** | **Not pooled** |

The common source-hour intersection is only a subset of each UTC and BA-local calendar day. In particular, 17 shared hours **does not** mean the remaining seven hours were absent in the data; they are included in exactly one of the calendar windows. No hourly source timestamps are imputed. Full 2024 event label rosters remain 51 original UTC event BA-days / 14 original episodes and 48 local BA-days / 13 original episodes, with 39 common labels, 12 UTC-only and 9 local-only.

### Interpretation

For the frozen 39 same-BA/date labels, the maximum actual recorded load **depends on which physical hourly window is used to define the day** in 29/39 observations. The disjoint-peak-timestamp count is independently reported and is also 29/39; this does not imply that grid physics changed or that one day convention is inherently correct. The BA-specific local−UTC mean archived peak APE shifts have different signs: −0.534 pp CISO, +0.795 pp AZPS, and −0.012 pp BPAT. These are *not* the event-minus-2023-control APE contrasts from E2's original Table 1; they are also not a forecast-skill improvement, causal treatment effect, or anthropogenic climate attribution.

**Why BPAT may look different:** its observed source-hour overlap spans 16–17 across these 17 date labels, compared with 17–17 for CISO and AZPS. Do not assign a cause to this without checking the actual original BA/date-hour table and the exact local calendar transitions; the 16-hour overlap must not be represented as an inferred climate mechanism.

### Scientific admission and reproducibility

- The source-verified first-issue time of the archived EIA-930 DF forecast remains **unestablished**. Only archived forecast *records* are described.
- The BA timezone mapping is used as an explicitly provisional reporting-time sensitivity, not historically operator-certified service-boundary provenance.
- Candidate ERA5 A/B/C masks are **not** independently approved BA operational geographic boundaries.
- Event days under UTC and local clocks are different selections and durations; analyses on same date labels do not isolate a clean causal effect of changing time conventions.
- The manuscript must distinguish source-boundary robustness from E2 historical matching (2024 event vs 2023 control) and future E3 climate-scenario analyses.
- Verification source: [workflow #47555051571](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47555051571). Reproduce with the same job and source-pinned artifacts. Do not invent a combined APE mean without explicitly chosen BA/date weights.

## Paper-ready Results text (descriptive)

"Among 39 2024 BA-event calendar labels shared by UTC and balancing-authority-local classifications (12 CISO, 10 AZPS and 17 BPAT), the two calendar definitions overlapped on average in 17.0, 17.0 and 16.1 physically identical original hourly observations, respectively. Recomputing the observed daily maximum over their respective source-hour windows changed the selected peak in all 12 CISO events, all 10 AZPS events and seven of 17 BPAT events. The corresponding mean local-minus-UTC archived peak APE difference was −0.534, +0.795 and −0.012 percentage points, respectively. This sensitivity concerns the aggregation boundaries and source-recorded discrepancies, rather than a change in the underlying observations or verified prospective forecast performance."

## Next decision

First add this discrete subsection to the E2 manuscript and reconcile figures without altering its original reference Table 1. Then proceed to separate out-of-time E3 BA × year weather–load source joins and admission; avoid claiming that the 23/24 already source-verified BA-years have passed ERA5 or predictive validation.
