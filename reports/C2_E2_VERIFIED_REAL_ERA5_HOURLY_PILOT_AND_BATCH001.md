# C2 E2 — Verified original ERA5 A/B/C hourly pilot and first 7-date batch handoff

**Verification date:** 2026-12-03. **Real data result:** [run #47164090549](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47164090549) completed successfully and archived observed genuine hourly ARCO ERA5 temperatures. **First seven-source-date batch:** [run #47169668777](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47169668777) submitted, still awaiting result at reporting time.

## Verified true-source hourly pilot

- First planned UTC date: **2023-01-01**.
- Source: `gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3`, original public ARCO ERA5.
- Bounded source grid: **5,472 grid cells per hour**.
- Source-preserving hourly rows: **288** = 24 UTC hourly starts × 4 BA × 3 proxy candidates.
- Original source weights hash SHA-256: A `e4e0990cd47e8517d01731231eb4ed3da06649840c99c5e87baadeee7c5b8cb3`; B `6526de6271ead635293f9d3d7165ea15c3e750a725788eb9b4d5a3d5eb5db0c8`; C `741d9e1b1101b6a018311803dee6e42fda8b5dacf26ccf40e876171383335361`.
- Pilot hourly CSV SHA-256: `dfe02484b989111f0b3f22b0b5ec2bde61899973c9b025dc14628a96fe615188`.
- Download run artifact `15757363724`: [real hourly pilot source](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47164090549/artifacts/15757363724), ZIP digest `98306447fbb09eba8ec6ebe07578922f5be69e96ffe3712b8cdcc6244465762f`, 17,115 bytes.
- Observed temperature source success means only that the pilot data can be fetched and verified, **not** that full local-day weather or matched APE is available.

## First original-hourly batch

- Script `scripts/c2_e2_local_day_era5_real_hourly_batch.py` retains true source **hourly** temperatures for each of the first 7 original required UTC dates, with per-date hashes and a combined 7-day file.
- Workflow `.github/workflows/c2-e2-local-era5-hourly-batch001.yml` retrieves the verified local-day hourly acquisition plan (run #47160136101) and original SHA-pinned weight artifacts A/B/C, and calls the existing genuine ARCO ERA5 24h grid extraction once per planned date.
- If all seven full UTC days succeed, expected source count is **7×24×4×3 = 2,016 genuine BA×proxy×hour rows**. This is an expectation, **not yet a measured batch result**.
- The new manifest records source-plan hash, original spatial-weight hashes, per-date hourly SHA-256, combined source file digest, source grid size, negative geo approval flags and explicit non-completion of all 60 batches.
- The generic BA-local aggregator `scripts/c2_e2_local_day_era5_hourly_aggregate_gate.py` has been aligned with both first-day pilot and seven-day batch manifest schema. It verifies SHA-pinned source data, rejects unrecognized manifest types and duplicate or missing required hours. Complete UTC-day batches may include unneeded hours; they are excluded from local-day aggregation and counted, not imputed.
- Synthetic contracts test both source-schema acceptance/rejection and DST local-day aggregation. Synthetic gate results are **not evidence of ERA5 retrieval**.

## Remaining admission gates

1. Verify the first seven-date ARCO ERA5 batch completes and its per-date hashes reconcile, then scale through remaining batches with source-hour SHA tracking.
2. Check all **78,264 required BA×proxy×hour observations** across the 48 local event BA-days and 1,039 historical preweather controls, accounting for 23/24/25-hour local days, 416 distinct UTC dates and 60 planned source-date batches.
3. Only then admit BA-local A/B/C daily mean temperatures and execute matching on the new local-day cohort. Preserve original UTC Table 1 unchanged.
4. Historical PUDL IANA zone applicability, independent BA spatial footprints and first-issued EIA DF forecast vintages remain unverified.
