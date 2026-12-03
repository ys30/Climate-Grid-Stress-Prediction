# C2 E2 — Verified true ERA5 hourly Batch 001 and expansion 002–004

**Date:** 2026-12-03. **Source status:** Batch 001 genuine ERA5 hourly data independently confirmed from GitHub Actions run [#47169668777](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47169668777), conclusion **success**. Local-day hourly completeness/manifest synthetic contracts [#47169793412](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47169793412) **success**. **No complete 60-batch result is claimed.**

## Genuine source measured, not synthesized

- Batch 001 covers UTC source days **2023-01-01 through 2023-01-07**.
- Actual source-preserved output: **2,016 BA×proxy×UTC-hour rows** = 7 dates × 24 hourly starts × 4 balancing-authority labels × 3 candidate A/B/C weight methods.
- Original frozen A/B/C weights checked against SHA-256:
  - A `e4e0990cd47e8517d01731231eb4ed3da06649840c99c5e87baadeee7c5b8cb3`
  - B `6526de6271ead635293f9d3d7165ea15c3e750a725788eb9b4d5a3d5eb5db0c8`
  - C `741d9e1b1101b6a018311803dee6e42fda8b5dacf26ccf40e876171383335361`
- Verified original source plan SHA-256: `9f0dbd0ed55552e048c78f864c7c207c072aebfbd2d54e61c22517fbd366fd9f`.
- Batch 001 combined hourly CSV SHA-256: `76f03f4ab4c2ef518eb98cdcc0e1eb8722050b2e16ca6016d859495c77a297d4`.
- Archived artifact ID `15762120365`; ZIP digest `af8182dd780228d19c3591fabc70dd3e57684cd7fdac7978eefc77e98724d72c`, 49,367 bytes. [Download source-verified original archive](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47169668777/artifacts/15762120365).
- Data source is genuine ARCO ERA5 and must preserve its hourly source-start timestamps; source spatial candidate masks A/B/C remain **UNAPPROVED BA footprints**.

## Parallel expansion

First three follow-on source batches 002–004 have been submitted through `.github/workflows/c2-e2-local-era5-hourly-batches002-004.yml`, [run #47176734947](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47176734947). Each independent job downloads the same frozen source plan and original A/B/C weight archives, executes the same SHA-checking hourly preservation code with distinct batch index, and uploads its own artifact. Maximum concurrent jobs 2 to constrain public remote weather IO. The workflow contains **three planned acquisition jobs**, not proof that any one of them finished; inspect per-job conclusions and source manifests.

The exact-hour demand remains **416 unique UTC source dates, 60 seven-day-or-smaller source batches, 9,745 unique UTC hour-start instants**. Source needs total **26,088 BA-hour keys**, each for A/B/C, requiring **78,264 actual BA×proxy×hour** values for the local cohort. The full-UTC-day batch output intentionally includes 4 BA labels (including SRP), which can exceed the requested 3 BA hourly keys. Source-day counts and actual local exposure coverage are separate metrics; do not report 2,016/78,264 as the exact covered fraction.

## Next validation

1. Read each 002–004 successful source manifest and exact combined hourly SHA; record verified source dates.
2. Scale remaining batches 005–060 with the same frozen source manifest and hash enforcement.
3. Run `scripts/c2_e2_local_day_era5_hourly_aggregate_gate.py` only when **all** required real source-hour keys have been reconciled. Missing hour hard-fails; no UTC daily means are shifted to mimic local hours.
4. Qualify candidate A/B/C weather local-day temperature and rerun predeclared historical matching against 48 new local-day events / 1,039 local historical controls, as a separate version from the original UTC-day 51-event/14-episode main Table 1.

**No matching, causal inference, prospective skill or first-issued DF vintage authentication has been established by these source-acquisition steps.**
