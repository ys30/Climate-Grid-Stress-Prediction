# C2 E2 — verified 20/60 real hourly ERA5 source batches; acquisition 021–040

**Status checked 2026-12-04.** This is an hourly original-source acquisition checkpoint, not a completed BA-local weather match.

## Confirmed historical source acquisition

| Source group | Run | Batch indices | Source verification | Real hourly source rows |
|---|---|---|---|---:|
| First seven UTC dates | [47169668777](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47169668777) | 001 | success | 2,016 |
| Next three batches | [47176734947](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47176734947) | 002–004 | all three jobs success | 6,048 |
| Six batches | [47209733970](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47209733970) | 005–010 | all six jobs success | 12,096 |
| Ten batches | [47222466079](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47222466079) | 011–020 | all ten jobs success; 10 downloadable original source artifacts | 20,160 |
| **Verified original extraction total** | | **001–020** | **20/60** source batches | **40,320** |

The first 20 source-date batches have 7 distinct UTC source dates each, for **140 unique UTC source days**. Each batch contains original ARCO ERA5 hourly temperatures for 24 UTC hourly starts × four spatial BA labels × three A/B/C proxy masks, 2,016 actual hourly source rows per batch.

This is **not** a statement that 40,320 of the required 78,264 BA×proxy×hour keys have passed local-day coverage: source archives contain SRP in addition to CISO/AZPS/BPAT and include hours unnecessary for specific candidate event/control windows.

The original SHA-pinned local-day acquisition plan was validated by [run 47160136101](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47160136101): 416 UTC source dates, 9,745 distinct UTC hour-start instants, 60 batches, 26,088 BA-hour demands and 78,264 requested BA×A/B/C×hour keys. Required matching cohort is 48 distinct source-verified 2024 BA-local event dates and 1,039 original 2023 pre-weather historical candidate BA-local days.

Original A/B/C weight SHA-256, unchanged across verified batches:
- A `e4e0990cd47e8517d01731231eb4ed3da06649840c99c5e87baadeee7c5b8cb3`
- B `6526de6271ead635293f9d3d7165ea15c3e750a725788eb9b4d5a3d5eb5db0c8`
- C `741d9e1b1101b6a018311803dee6e42fda8b5dacf26ccf40e876171383335361`

Source acquisition plan SHA `9f0dbd0ed55552e048c78f864c7c207c072aebfbd366fd9f`.

## Independent original-source archive audit

- [Independent audit run 47209808691](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47209808691) succeeded for Batch 001–004, confirming 28 distinct source dates, 8,064 hourly rows and source per-day/joint hashes.
- [Independent audit run 47222487971](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47222487971) succeeded for Batch 001–007, confirming 49 source dates, 14,112 hourly rows.
- A new [independent audit workflow for all 001–020, run 47435033918](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47435033918), was just submitted; its conclusion is **not yet verified**. It explicitly downloads original artifacts from four completed source workflows, checks complete 288 BA×proxy×UTC-hour keys per date, no overlap, frozen original spatial weight digests and source plan SHA and per-date/joint CSV SHA-256.

## Current active acquisition wave

Two separately versioned public source workflows are queued:
- [Batch 021–030 run 47435001391](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47435001391)
- [Batch 031–040 run 47435006368](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47435006368)

Each is a ten-job matrix, `max-parallel: 2`, and uses `scripts/c2_e2_local_day_era5_real_hourly_batch.py` with the immutable original source-plan artifact, original weight archives, real ARCO ERA5 bounded 24-hour source grid and per-date/joint SHA output. Their queued source records **are not included** in the 40,320 verified extracted hourly rows.

## Remaining work and scientific admission gates

1. Require the independent batch 001–020 audit success; resolve any source-hash, historical archive or UTC-hour gaps before using new batches in aggregate exposure calculations.
2. Complete additional genuine hourly archive batches 021–060 and independently reconcile all 60 against the immutable 416-date source plan.
3. Run strict `scripts/c2_e2_local_day_era5_hourly_aggregate_gate.py` for exact 23/24/25-hour local-day BA×A/B/C exposures and confirm 78,264 demanded BA×proxy×hour keys with no imputation.
4. Only then execute chronological 2024 event / past 2023 control one-to-one historical matching with local-day observed peak and ERA5 temperatures, reporting coverage and sensitivity distinctly from the source-frozen original UTC-day 51-event/14-episode Table 1.

The original DF first-issued vintage is not independently authenticated, PUDL historical BA timezone applicability is secondary-source metadata and A/B/C proxy BA geographies are not independently validated. Real data extraction successes do not themselves establish prospective forecast skill, causal climate attribution or matched APE estimates.
