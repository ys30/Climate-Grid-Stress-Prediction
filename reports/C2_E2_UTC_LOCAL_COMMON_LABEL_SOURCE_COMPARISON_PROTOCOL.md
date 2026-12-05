# C2 E2 — paired UTC vs BA-local event-definition comparison: controlled interpretation protocol

**Checkpoint 2026-12-05 UTC.** The original UTC-day cohort, with **51 event BA-days and 14 episodes**, and the separately constructed BA-local reporting-day cohort, with **48 event BA-days and 13 episodes**, are source-verified but are **not the same set of hourly intervals**. The source-verified hourly ERA5 BA-local reconstruction and 54 descriptive historical APE match scenarios are recorded in [the complete source hourly audit](C2_E2_VERIFIED_REAL_ALL60_LOCAL_ERA5_AND_MATCHING_PROTOCOL.md), and original UTC Table 1 stays frozen.

## New actual-data diagnostic, deliberately limited

A reproducible new script `scripts/c2_e2_utc_local_event_label_overlap.py` reads the two original authentic 2024 EIA-930 event files from different archived source pipelines (UTC: [run 46317755553](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46317755553); BA-local: [run 47156451163](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47156451163)). It checks exactly the frozen BA-day/episode counts and does **not reselect extremes** or overwrite the original datasets.

For each BA, this diagnostic will report the intersection of **BA + calendar date labels** in the UTC and local event rosters; UTC-only and local-only labels; Jaccard overlap; and on a shared BA/date label, both observed peaks and both archived APE values. Numeric results are only admissible **after source-run [#47493919439](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47493919439) completes all actual archive retrieval, roster validation, and output steps**.

**A matched date label is NOT the same physical day.** A 2024-07-10 UTC window and a 2024-07-10 America/Los_Angeles window contain different 24-hour collections. The selected day may have different demand peaks and DF APE even when both labels appear in the extreme-event list. This same-date comparison is **not** a within-identical-physical-event causal test or fully isolated UTC conversion effect. Similarly, the original 51-event/14-episode vs local 48-event/13-episode APE-matching estimates are different descriptive estimands.

## Scientific next steps after event-label audit

1. If original high-resolution EIA-930 D/DF source data remain available, construct explicit **physical hourly overlap** between source windows for the shared date labels, preserving end-of-hour semantics and source hashes. Attribute daily peak-hour changes only when the original hourly source intervals and peak timestamps can be compared.
2. Compare 2024 events under a frozen **common source-hour physical event definition** where possible; use both hour-grouping conventions only as aggregation sensitivity. Require a real defined common target and do not silently claim an event-level one-to-one identity.
3. Preserve 2023 preweather candidate-control eligibility, BA/month/weekdays and historical forecast APE; changing weather windows and control choices should be reported as distinct selection pathways.
4. The source-verified **234 episode deletion-and-re-Hungarian** scenarios have been independently reconciled [run 47489883314](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47489883314). These yield **36** scenario-level sign flips, **53** scenarios with control reassignment and **62** scenarios gaining at least one new matched event. They do not quantify full bootstrap matching-selection uncertainty. The 54 original local-day fixed-match cluster-bootstrap intervals all include zero, and few independent episodes remain.
5. Only pursue inferential, causal, prospective-forecast or validated operational-BA geography claims after confirming historical reporting-zone rules, BA boundary approval, first-issued historical EIA day-ahead DF vintage and additional independent event clusters.

**Status:** new UTC/local event-label audit is submitted, not claimed successful at this checkpoint. No new overlap numbers are asserted in this document.
