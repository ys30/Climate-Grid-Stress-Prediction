# C2 E2 — First real local-day matching results: coverage, selection, and episode uncertainty gates

**Checkpoint:** 2026-12-04. This document reports only verified real data conclusions. The source-derived matching run [#47464670127](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47464670127) completed its real download, 54-scenario Hungarian matching, numerical output and artifact-upload steps. Its complete real matched archive: [artifact 15911765654](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47464670127/artifacts/15911765654).

## Main exploratory sensitivity: adjacent-month, same weekday, ±10% observed peak, ≤2 °C genuine ERA5 local-day mean

| BA | 2024 event days | Original local episodes | A matched / mean APE pp | B matched / mean APE pp | C matched / mean APE pp |
|---|---:|---:|---|---|---|
| CISO | 17 | 5 | 8 / +1.009 | 8 / +1.009 | 9 / +0.384 |
| AZPS | 13 | 4 | 13 / −0.713 | 13 / −0.476 | 13 / −0.910 |
| BPAT | 18 | 4 | 8 / −0.570 | 8 / −0.570 | 11 / +0.087 |

The corresponding **fully matched** (all member days matched) source-local event episode counts from the original real 54-cell CSV were **CISO A/B/C = 1/1/1 of 5**; **AZPS = 4/4/4 of 4**; **BPAT = 2/2/3 of 4**. A fully matched episode is *not* the same as an episode contributing any matches; do not use these counts as the episode bootstrap cluster eligibility denominator.

All APE contrasts represent matched **archived** day-ahead demand forecast absolute percentage error for 2024 selected event BA-days **minus** 2023 selected historical control BA-days, in percentage points. These are not all-event contrasts, not prediction performance improvements, and not causal effects. Spatial proxies A/B/C change selection/eligibility of historical controls: for example BPAT's mean changes sign simultaneously with an expansion from eight to eleven matched event days under mask C. This is not an isolated effect of the mask's spatial geography on an unchanged matched set.

## Fully verified underlying hourly weather admission

Original true ARCO ERA5 source audit [#47459378981](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47459378981) successfully checked all 60 source batches and covered **78,264/78,264** required BA×A/B/C×UTC-hour keys. It yielded 3,261 complete BA-local ERA5 daily temperature entries for the **48 2024 extreme load event BA-days + 1,039 source-qualified 2023 historical candidate BA-days**. No UTC daily mean was relabeled or missing local hour imputed.

## Bootstrap execution status, independent of green run icons

A previous workflow [#47464847972](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47464847972) had **success** status but **skipped** the real matched-pair download, 3,000-draw episode cluster resampling and artifact upload because the matching run had not completed when the readiness check was evaluated. **That green job yields no empirical confidence intervals or leave-one-out findings**.

Follow-up [#47470107720](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47470107720) and corrected-workflow [#47470872691](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47470872691) were **queued** at this checkpoint, with no empirically produced uncertainty archive yet. The gate was changed to **exit with failure** rather than silently skip the real statistical work if the upstream match is unavailable. Additional real-statistics validation rejects nonfinite/negative archived source APE (including a NaN comparison edge case; commits `6f5c1131`, `9e8b9ce6`). These are correctness changes, not new data results.

The episode bootstrap will use 2024 persistent **event episodes**, not independent event days, as resampling units. Small effective numbers of episodes can require withholding a percentile interval; the script does not propagate the uncertainty of redoing the Hungarian matching, geographic proxy validation, EIA DF original issuance vintage or observational selection. Fixed-matching leave-one-episode-out is a sensitivity diagnostic, not a corrected causal estimator.

## Paper interpretation gate

Do not assert a significant weather forecast-error effect from these matched event-day means. The original UTC-day 51-event/14-episode design and nine descriptive contrasts remain frozen and separate; the 48-event/13-episode local-day analysis changes the cohort and its matching support. The historical archived DF issue-time vintage, BA historical zone authority and spatial footprint definition are not independently established, even though the genuine ERA5 hour-level source coverage is now complete.
