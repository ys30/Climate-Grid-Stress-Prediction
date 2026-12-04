# C2 E2 — 2026-12-04 source-verified ERA5 progress and final all-hour admission gate

## Evidence checked live from GitHub Actions

- **Original real-source extraction completed:** Batches **001–020**, all individual source jobs successful across [001](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47169668777), [002–004](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47176734947), [005–010](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47209733970), and [011–020](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47222466079).
- **Independent full-source reconfirmation for 001–020 passed**: [audit run #47435033918](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47435033918), 140 UTC original source days, 40,320 BA×proxy×hourly source records, no lost original SHA-256 or hourly keys in the independent original artifact replay.
- **Additional successful original source jobs at this checkpoint**: Batches **021, 022, 023, 024** in [#47435001391](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47435001391); Batches **031, 032, 033, 034** in [#47435006368](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47435006368), each original 7-UTC-date batch yielding 2,016 hourly source records. The remaining 023–030/031–040 matrix jobs were not all complete. These eight newly successful batches are **not** yet part of the successful independent 001–020 audit.
- **Total successful source jobs:** **28/60**, 196 unique planned UTC source dates, 56,448 actually output four-BA×three-proxy×24-hourly source rows. This is a source output count, not a numerator for qualified local BA-day weather coverage.

## Active and planned 2026-12-04 source waves

- Existing [021–030](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47435001391) and [031–040](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47435006368) wave jobs still running/queued at checkpoint.
- Newly launched [041–050 run #47436032427](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47436032427), workflow `.github/workflows/c2-e2-local-era5-hourly-batches041-050.yml`.
- Newly launched [051–060 run #47436035376](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47436035376), workflow `.github/workflows/c2-e2-local-era5-hourly-batches051-060.yml`.

All four source-wave workflows retain the same public ARCO ERA5 hourly data path, original frozen A/B/C candidate spatial weight CSV SHA-256 values, original hourly source acquisition plan SHA and independent per-UTC-day source CSV SHA. Their additional queued jobs are **not certified as retrieved**.

## Final all-60 original source and BA-local hourly admission

Workflow: `.github/workflows/c2-e2-final-all60-local-real-era5-hourly-audit.yml`. The workflow first requires all eight upstream source workflow runs (001, 002–004, 005–010, 011–020, 021–030, 031–040, 041–050, 051–060) to report `success`. If incomplete, it does not pretend the original archives are complete or create a final weather exposure table.

When complete, it will:

1. Re-download all **60** original hourly archive artifacts and the **source-verified local-hour acquisition plan**, not use any simulated or daily UTC mean substitution.
2. Independently SHA-check every source-date and joined batch-hourly CSV, exact `24 × 4 BA × 3 ABC` source rows/day, original plan SHA and A/B/C weight source digests; reject missing, duplicate or overlapping source times.
3. Use `scripts/c2_e2_local_day_era5_hourly_aggregate_gate.py` to source-verify and aggregate **48 event BA-local days + 1,039 2023 pre-weather control BA-local days**, each 23/24/25 hours as appropriate. The original fourth source BA (SRP) is source-audited but explicitly excluded and counted from the CISO/AZPS/BPAT study cohort.
4. Fail closed unless all **78,264** required BA×A/B/C×UTC-hour keys are present exactly once and **3,261** BA-local daily A/B/C exposure records (1,087 × 3) are constructed with no hourly infill.
5. Upload distinct original source audit and complete source-hour BA-local temperature tables. These are **NOT historical matched APE results**; matching requires a later separately versioned analysis.

An initial YAML `push` validation attempt [#47436143767](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47436143767) failed **before running any job** because an unquoted colon in the action step name was invalid YAML. The title was quoted in commit `6d9dd183`, and the GitHub workflow endpoint subsequently reports the named workflow **active**. That configuration rejection is **not** a failed original ERA5 data retrieval.

## Scientific limitations unchanged

The current accepted original UTC-day E2 cohort remains **51 BA-event days, 14 original episodes**, with nine descriptive A/B/C historical contrasts untouched. The separate local-day sensitivity has **48 load-event BA-days, 13 episodes**, and **1,039 pre-weather historical controls**. Until all real hourly ERA5 source records qualify, there are no new local-day historical ERA5-matched APE contrasts. PUDL-based BA historical time-zone mapping, A/B/C operational geography and original first-issued archived EIA DF vintages are not independently authenticated. Neither descriptive matching nor archived forecast error is prospective skill or causal climate-change attribution.
