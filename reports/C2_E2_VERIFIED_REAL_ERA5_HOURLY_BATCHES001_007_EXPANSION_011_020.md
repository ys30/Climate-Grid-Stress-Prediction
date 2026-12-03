# C2 E2 — ERA5 real hourly progress: verified 001–007 source jobs, independent QA and extraction 011–020

**As checked 2026-12-03 (Mountain Time).** Preserve separation between successfully acquired actual ARCO ERA5 hours and any queued/pending new batch runs.

## Evidence observed in original GitHub Actions

- [Run 47169668777](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47169668777): **Batch 001 success**, 7 UTC source days (2023-01-01 to 2023-01-07), 2,016 true hourly BA×A/B/C source rows.
- [Run 47176734947](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47176734947): **Batches 002–004 all success**, 7 source dates / 2,016 rows each (2023-01-08 through 2023-01-28).
- [Run 47209733970](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47209733970): **Batches 005, 006, 007 success** as seen in job conclusions and decoded source logs; each 7 UTC dates / 2,016 source rows (2023-01-29 to 2023-02-18). Batches 008–010 were **queued**, not yet verified.

**Actual successfully retrieved source total thus far:** **7 batches × 7 UTC dates = 49 distinct source UTC days**, **7 × 2,016 = 14,112 actual hourly BA×A/B/C source records**. This includes the fourth BA label SRP provided by the original four-BA spatial weights; it is **not** an observation of 14,112 of the 78,264 required three-BA source-hour keys satisfied, because the required cohort windows and BA mix differ.

- All successful batches 001–007 used original unchanged candidate A/B/C weight digests: A `e4e0990cd47e8517d01731231eb4ed3da06649840c99c5e87baadeee7c5b8cb3`, B `6526de6271ead635293f9d3d7165ea15c3e750a725788eb9b4d5a3d5eb5db0c8`, C `741d9e1b1101b6a018311803dee6e42fda8b5dacf26ccf40e876171383335361`.
- Original local-hour acquisition source-plan SHA: `9f0dbd0ed55552e048c78f864c7c207c072aebfbd2d54e61c22517fbd366fd9f`.

## Independent source audit

[Independent audit run 47209808691](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47209808691) **successfully re-downloaded and validated original Batch 001–004 source files**, checked all per-UTC-date and combined-hourly SHA digests, verified exact 24-hour × 4 BA × 3 candidate proxy keys for all 28 UTC days and detected no date overlap. The successful auditor reported **28 UTC source days / 8,064 rows**. This is an independent second verification, not only original workflow success.

A new independent audit [run 47222487971](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47222487971) is queued for **Batches 001–007**. Until that CI run succeeds, the new batches 005–007 are considered successful original source extractions but *not independently revalidated in one seven-batch audit*.

## Source acquisition expansion

A new immutable hourly ERA5 source extraction matrix for **Batches 011–020** is submitted in `.github/workflows/c2-e2-local-era5-hourly-batches011-020.yml`, [run 47222466079](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47222466079). It uses the same previously verified exact-hour source plan, same frozen A/B/C weight artifacts and the original `scripts/c2_e2_local_day_era5_real_hourly_batch.py` reader, with `max-parallel: 2` to control concurrent public source IO. These 10 jobs are **queued**; no new hourly data from 011–020 are yet counted.

The earlier **Batches 008–010** continue in run 47209733970 and were queued at this checkpoint.

## Outstanding scientific gates

The verified source-derived plan requires **416 distinct UTC source dates**, 60 batches, and **78,264 required BA×A/B/C×hour observations** across 48 local 2024 event BA-days and 1,039 preweather 2023 control BA-days. Complete provenance must be checked after all source acquisitions, including DST 23/25-hour local intervals. No weather source record may be simulated or a daily UTC mean relabeled as a local daily mean.

BA reporting-zone historical authority remains unconfirmed, A/B/C maps are candidate unapproved footprints, archived original first-issued EIA DF vintage is unverified, and no local-day one-to-one ERA5-matched APE or causal result is reported. The original 51 UTC BA event days/14 episodes and nine main descriptive estimates remain frozen.
