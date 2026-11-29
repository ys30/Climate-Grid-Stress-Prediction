# C2 E2 full-cohort A/B/C weather preflight (2026-11-29)

This protocol follows the successful six-day original public ARCO ERA5 A/B/C pilot (run 46295173307, artifact 15324455833). Three event/control pairs showed one **BPAT ±2°C** eligibility reversal between unapproved candidate mask definitions; this is not a full-cohort result.

## Frozen denominator

Use the original verified 2024 observed-demand persistent P95 event registry, **51 event dates** across CISO (17, 5 episodes), AZPS (16, 5 episodes), BPAT (18, 4 episodes). SRP is excluded from this particular comparison because its 2023 historical-control source failed the established annual coverage gate. The 2023 candidate control pool must derive solely from the already source-verified D/DF QCs: full 24-hour UTC D/DF days, positive D, 0.5<=DF/D<=2, below original 2024 BA P95 reference. Never resample or drop original 2024 events when weather is missing.

## Next execution gate

1. Export unchanged source-verified event and historical control cohorts and pin SHA-256 of their exact CSV bytes.
2. Acquire **all necessary real ARCO ERA5 hourly grids** for all 2024 event and 2023 control dates, using the same exact UTC grid and original independently pinned A/B/C weight CSVs. Require all 24 distinct hours 00:00-23:00 per BA/proxy/day; reject missing hours, duplicated hours, partial grids, unit mismatch or incomplete BA mask.
3. Produce daily A/B/C CSV + distinct adjacent manifests; preserve original upstream Actions run/artifact IDs, byte digests, weight digests, retrieval provenance and UTC valid times. Avoid presenting a self-written manifest as independent source authentication.
4. Run the new `scripts/c2_e2_frozen_cohort_gate.py` before `scripts/c2_e2_spatial_proxy_matching_robustness.py`; both require identical original event/control dates across all masks. The preflight checks the frozen 51 dates and 14 episode IDs, CSV digests, and exact weather date sets. Structural preflight does **not** approve source provenance or weather geography.
5. Compare identical original denominators and exact weekdays, 10% demand-peak tolerance, same month/adjacent-month windows and ±2/4/6°C daily mean temperature. Report matched dates, no-candidate days, competition for a unique prior-year control and episodes fully matched. No mask ranking or inferential claims from the 3-pair pilot.

## Scientific admissions (still blocked)

Historical BA service areas and load-weighted exposures are unapproved, EIA reported DF original issue-time forecast vintage has not been independently certified, and full source-period ERA5 A/B/C extraction has not yet passed. The six-day empirical pilot only supports sensitivity of *candidate* weather exposure; it does not demonstrate causal climate attribution, prospective forecasting skill or calibrated PyPSA capacity adequacy. E3 CMIP6 and E4 PyPSA remain downstream research stages, not completed empirical results.
