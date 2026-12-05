# C2 E2 source audit → E3 climate-stress / PyPSA handoff (2026-12-05)

## Verified source status (not a model evaluation)

This document reconciles **already committed source-verified metadata**, not a new run of raw hourly simulations.

- Wave 1: **8/8** BA-years pass immutable artifact SHA and annual source checks; evidence: [Wave 1 status](../docs/E2_WAVE1_VERIFIED_STATUS.json).
- Wave 2: **6/6** pass; evidence: [Wave 2 status](../docs/E2_WAVE2_VERIFIED_STATUS.json).
- Wave 3: **8/9** pass; **AZPS 2023 fails the strict source gate**; evidence: [Wave 3 status](../docs/E2_WAVE3_VERIFIED_STATUS.json).
- Standalone independently verified CISO 2024: **1/1**; evidence: [CISO 2024 status](../docs/E2_CISO2024_STANDALONE_SOURCE_STATUS.json).
- Across four BAs (CISO, AZPS, BPAT, SRP) × six years (2020–2025), **23/24 BA-years have passed source-only gates**, not 24/24. No overlap exists between these standalone and Wave 1–3 slots.

The AZPS 2023 diagnostic finds **8760 original timestamps**, but **two negative source demand values** (2023-12-19 20:00 UTC: −21897 MW; 2023-12-28 21:00 UTC: −10944 MW), leaving 8758 strictly valid demand hours and **failing** the annual source admission. Source: [AZPS 2023 diagnosis](../docs/E2_AZPS2023_DIAGNOSTIC_STATUS.json). A complete timestamp grid is **not** a complete physically admissible demand series. Do not impute, silently delete, relabel, or declare the BA-year fully source-qualified. A separate row-level masked-day sensitivity may be explored only with a new versioned protocol, never by overwriting this decision.

## New verified UTC/local source-hour boundary gate

The unchanged frozen UTC 2024 extreme-load event cohort contains **51 BA-days / 14 episodes**, while an independently reconstructed BA-local day sensitivity contains **48 BA-days / 13 episodes**. Their exact BA/date-label overlap is **39** (CISO 12, AZPS 10, BPAT 17), with 12 UTC-only and 9 local-only labels. Evidence: [original overlap report](C2_E2_REAL_UTC_LOCAL_39_COMMON_EVENT_LABELS_AND_HOURLY_GATE.md), [original source run #47493919439](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47493919439).

**Source-run #47496155485 completed successfully**, including genuine original EIA-930 D/DF zip downloads, physical-hour reconstruction on common BA/date labels, exact peak/APE reproduction, and DST / source-missing-hour tests. [Successful run](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47496155485), artifact **15923716470**. The run's original CSV outputs are authoritative for any quantitative hour-overlap/peak-change claims; **the present report does not invent uninspected artifact values**. Same BA/date labels do not imply identical source-hour windows.

## Research admission decision

1. **E2 descriptive publication track: conditionally advance.** UTC vs BA-local cohorts and spatial-proxy sensitivities must be separately labeled; do not pool their matched APE estimates without recalculation on the same physical hours and clearly defined selection conditioning.
2. **Historical source ingestion: 23/24 SOURCE_ONLY.** AZPS 2023 is blocked by invalid original demand values; code in `scripts/c2_eia930_wave_status_matrix.py` remains the single machine-readable source-only gate.
3. **EIA-930 DF operational-forecast claim: NOT ADMITTED.** Archived day-ahead forecast records do not prove original first-issue-time forecast vintages.
4. **ERA5 geographically validated BA exposures: NOT ADMITTED.** Candidate masks A/B/C are sensitivity proxies until operator/independent BA boundary provenance and cross-date weather join are established.
5. **Future climate attribution and prospective PyPSA stress claims: NOT ADMITTED.** No inference may be promoted by carrying source-only completeness into a prediction or causal badge.

## Next physically defensible E3/PyPSA contract

**Stage A — frozen 2020–2025 retrospective weather–load join.** Only use independently admitted BA-year source hours and verified weather timestamp/proxy coordinates. Explicitly track 23/24 source-only coverage, actual valid hourly overlap, missingness and DST per BA-year. Preserve AZPS 2023 raw anomalous rows in quarantine and publish any alternative masked-day panel separately.

**Stage B — out-of-time stress diagnostics.** Separate (i) recorded load-tail event frequency and duration, (ii) weather anomaly/persistence, and (iii) retrospective forecast-record discrepancies. Apply year-blocked validation, event-block uncertainty, and forecast-feature availability constraints. Avoid conditioning on observed peak load for a *prospective* prediction task (it remains a valid explicit descriptive matching caliper in E2).

**Stage C — future SSP weather exposure scenarios.** For each climate model, SSP1-2.6/SSP2-4.5/SSP3-7.0/SSP5-8.5, horizon 2030/2040/2050, specify observational baseline, calendar treatment, spatial regridding, bias adjustment fitted exclusively on historical periods, and held-out extreme-event diagnostics. Do not fabricate scenarios or infer a forced climate signal from 2024 event-control contrasts.

**Stage D — PyPSA network stress.** Build BA/zone mapped weather-dependent demand and generation inputs with documented spatial admission. Report energy balances, peak net load, thermal/renewable capacity, storage, line limits, load shedding and solver status, separating fixed-network sensitivity from capacity-expansion counterfactuals. For each scenario run publish input checksums, scenario seeds, solver provenance, energy-balance residuals, and failures; avoid claims about actual blackout risk without adequacy validation.

**Priority:** extract verified physical-hour intersection CSV from artifact 15923716470 and publish exact BA-level figures; then close the verified ERA5×EIA source joins before promoting any C2 result to future scenarios.

## Evidence boundaries

This is a retrospective, source-audited progress handoff. It neither modifies the 51-day frozen event cohort nor asserts completion of CMIP6/PyPSA simulation. No new empirical model outputs are claimed in this note.
