# C2 E2 — Verified ERA5 hourly source batches 001–004 and expansion 005–010

**Date:** 2026-12-03. This report separates actual verified genuine ERA5 source delivery from queued additional acquisition and queued independent reconciliation.

## Verified source data acquired

The original first seven-day hourly source batch `001` completed successfully under [run #47169668777](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47169668777), artifact `15762120365`, 2,016 real BA×ABC×hour observations. Follow-on batches 002, 003 and 004 each completed successfully under [run #47176734947](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47176734947) with **2,016** genuine hourly rows per batch, exactly 7 UTC source dates each. They all used frozen original A/B/C source weight SHA fingerprints and identical original local-day hourly plan SHA.

| Source batch | UTC source dates | Real rows | GitHub artifact ID | ZIP SHA-256 | Job result |
|---|---|---:|---|---|---|
| 001 | 2023-01-01 to 2023-01-07 | 2,016 | `15762120365` | `af8182dd780228d19c3591fabc70dd3e57684cd7fdac7978eefc77e98724d72c` | success |
| 002 | 2023-01-08 to 2023-01-14 | 2,016 | `15776706709` | `370867c8d46c3779f186038d441e7a45e049eea38f8ec7531be4ecda9c1f5b66` | success |
| 003 | 2023-01-15 to 2023-01-21 | 2,016 | `15761833796` | `c19b9337dd6cfdcd624f94ad19747dcf1c9ea9caa9142b678fc864aaaf304d05` | success |
| 004 | 2023-01-22 to 2023-01-28 | 2,016 | `15776802914` | `e05467e8cd29998e72ee94c1bde54db195e7130463ebf024a9626cad5765d1ec` | success |

**Verified total from the original actual source job logs:** 28 distinct planned UTC source days and 8,064 full-UTC-source BA×ABC×hourly rows. This is a source-acquisition output count, *not* a count of qualified local-day weather exposures or percentage of the 78,264 requested BA×ABC×hour keys.

Original source weights (all four batches): `A=e4e0990cd47e8517d01731231eb4ed3da06649840c99c5e87baadeee7c5b8cb3`; `B=6526de6271ead635293f9d3d7165ea15c3e750a725788eb9b4d5a3d5eb5db0c8`; `C=741d9e1b1101b6a018311803dee6e42fda8b5dacf26ccf40e876171383335361`.

Original local-hour plan SHA: `9f0dbd0ed55552e048c78f864c7c207c072aebfbd2d54e61c22517fbd366fd9f`.

## New expansion and independent audit

The [batch 005–010 source workflow #47209733970](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47209733970) has been queued as a six-job matrix with maximum two concurrently active data-extraction jobs. Each job downloads the original frozen weight ZIPs and the successful local-hour source plan; it produces unique per-batch hourly output, with per-source-date and joined CSV hashes. **No 005–010 real temperatures have been certified as retrieved at the time of this report.**

Independent retrospective audit code: `scripts/c2_e2_audit_real_local_hourly_era5_batches.py`; its workflow [#47209808691](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47209808691) re-downloads completed original batch 001–004 archives, verifies the original plan hash, original A/B/C weights, each source date's CSV hash and expected 288 BA×ABC×hour keys, each joined source CSV's SHA and 2,016-row cardinality, and rejects overlaps. **This independent audit is pending its own completed successful CI run**: prior original acquisition run successes do not substitute for this additional audit.

## Outstanding admission gates

The 48 new 2024 local-day high-load event BA-days and 1,039 2023 pre-weather historical control BA-days require 78,264 BA×A/B/C×hour keys across 416 unique UTC source dates and 60 source batches. Complete provenance-verified hourly source data must be acquired before the local-day aggregator can compute weather; only then can same-weekday / adjacent-month / peak and weather-caliper one-to-one matching be executed. The original 51 UTC event-days / 14 UTC episodes and their nine matched results remain unchanged.

The published original EIA historical first-issued DF forecasts are not verified by these tasks; candidate geographic masks remain unapproved; PUDL historical BA timezone mappings have not been independently confirmed for every source year. No weather-matched APE, prospective forecast skill or climate-change attribution is inferred from source-hour acquisition alone.
