# C2 E2 — Verified exact-hour ERA5 plan and gated local-day weather aggregation

**Plan status:** [source-cohort-derived hour acquisition workflow #47160136101](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47160136101) **success**. **Hourly genuine ARCO ERA5 extraction:** [first-day pilot #47164090549](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47164090549) had not completed at the time of this document. Numeric plan requirements are **source-hour requests**, not weather observations obtained.

## Exact source requirements from successful plan

- Frozen separately versioned BA-local cohort: **48** 2024 persistent extreme-load event BA-days, **1,039** 2023 preweather control BA-days.
- **416** unique required UTC calendar dates and **9,745** distinct UTC hour-start instants; planned in **60** seven-day-or-smaller source-date batches.
- BA-specific requested source-hour keys: **CISO 8,856; AZPS 8,472; BPAT 8,760**; total **26,088 BA-hours**.
- Three provisional ERA5 temperature proxies A/B/C per BA/hour, hence **78,264 required BA×proxy×hour observations** (some UTC instants shared by BAs; one original grid extraction can serve several BA/proxy weight calculations).
- Exact plan archived as GitHub Actions artifact **15755092863**, [download](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47160136101/artifacts/15755092863); ZIP SHA-256 **19ed7d023fb950c9e44c7ac81d8fddcc721d9b3bbbeb254bcf85d470adffe10f**.
- All figures above were read from the successful CI job log of the immutable local-day original-event/control plan, not predicted from event counts.

## Implementation milestone

A real-source fail-closed local-day exposure reader/aggregator has been added:

- `scripts/c2_e2_local_day_era5_hourly_aggregate_gate.py`.
- Synthetic gate tests: `tests/test_c2_e2_local_day_era5_hourly_aggregate_gate.py`.
- Automatic test workflow: `.github/workflows/c2-e2-local-era5-aggregate-contracts.yml`.

It reads the original plan's local-day exposure windows with 23/24/25 expected local hours, requires a one-to-one match of every original requested BA/proxy/UTC-hour-start key to a source-validated real hourly temperature, checks fixed source-byte SHA-256 manifests, rejects duplicated timestamps and nonfinite/out-of-range temperatures, and produces exact BA-local daily means and maxima. Complete UTC source-day batches can include extra hours not used by a particular BA-local window; these are separately counted and excluded **without imputation or data alteration**. Missing requested observations cause a hard failure.

This program does not itself retrieve or invent ERA5 temperatures. It is an acceptance gate for all real hourly source batches. Its own test workflow verifies contracts on explicitly synthetic fixtures only; **tests are not evidence that source ERA5 hours have been retrieved**. A source pilot success alone also does not imply coverage of all 78,264 required BA×proxy×hour observations.

## Publication limitations

The A/B/C geographic candidate weights remain unapproved BA territory definitions, the PUDL IANA report-zone mapping has not been independently verified against 2023/2024 official BA change records, and EIA historical DF original first-issue vintages are still unverified. Original 51-event/14-episode UTC baseline Table 1 remains untouched. Full BA-local weather-matched APE contrasts cannot be claimed until all real ERA5 hourly source archives pass the gate, and the one-to-one matching process is rerun using the 48-event/1,039-preweather-control local-day cohort.

## Next reproducible tasks

1. Validate first real hourly pilot artifact and original A/B/C frozen spatial weight digests.
2. Implement per-batch original-hourly fetches in reproducible 7-day chunks, preserving BA/proxy hourly CSV hashes (rather than only collapsed daily summaries).
3. Reconcile all 60 batches, confirm complete 78,264 required BA×proxy×hour keys, and run the strict local-day aggregate gate.
4. Only then compare new local-day temperature-caliper matched APE with the original UTC case study using a separately versioned analysis.
