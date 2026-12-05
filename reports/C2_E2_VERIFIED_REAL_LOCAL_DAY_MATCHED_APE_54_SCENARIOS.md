# C2 E2 — VERIFIED real 2024/2023 BA-local-day ERA5 A/B/C historical matched APE results

**Run status:** [genuine source-locked Hungarian matching #47464670127](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47464670127) **completed successfully**. The job executed its matching step, generated all 54 BA×proxy×month-window×caliper scenarios, and uploaded true-source result artifact **15911765654** ([download](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47464670127/artifacts/15911765654), ZIP SHA-256 `abb7ca872c687bc57ce3f405666c73a406a1ab80629896bf7eea4b4e93ef588e`). The source-matched BA-local ERA5 daily weather SHA `a5559911d6996d8462e3111ba56aadb9df328718d2494b94670d525590ca32c4` was reported in the successful workflow's scientific admission manifest.

## Verified design and source provenance

The **separately defined BA-local** event set contains **48 2024 event BA-days / 13 persistent local episodes** (CISO 17 days/5 episodes; AZPS 13/4; BPAT 18/4). All **1,039 qualified 2023 source BA-local candidate control days** (CISO 352; AZPS 340; BPAT 347) are pre-event historical data. The source daily A/B/C temperatures are **3,261 true BA-local-day exposure rows reconstructed from SHA-audited complete original hourly ERA5 sources** ([#47459378981](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47459378981)), with 78,264/78,264 requested source hour keys present.

The Hungarian one-to-one matching is **separately rerun** for each BA, proxy A/B/C, same month vs adjacent month, and absolute temperature-caliper 2/4/6 °C. Controls must have the identical weekday and observed load peak difference <=10%; each historical control can be selected only once in each scenario. Reported error contrast is archived EIA DF peak APE for selected 2024 event BA-day **minus** selected 2023 historical-control BA-day, in **percentage points**, not model accuracy, not a causal contrast.

## Verified real matching examples: adjacent month ±2°C

| BA | A matched / events | A selected event-minus-control APE pp | B matched / events | B APE pp | C matched / events | C APE pp |
|---|---:|---:|---:|---:|---:|---:|
| CISO | 8 / 17 | +1.009438 | 8 / 17 | +1.009438 | 9 / 17 | +0.383848 |
| AZPS | 13 / 13 | −0.713335 | 13 / 13 | −0.476014 | 13 / 13 | −0.909960 |
| BPAT | 8 / 18 | −0.570250 | 8 / 18 | −0.570250 | 11 / 18 | +0.087091 |

**Source of all numeric entries:** actual successful real-data CI job #47464670127, `local_real_ERA5_ABC_matched_APE_summary.csv` echoed to original job log. The full 54-row table and selected event/control BA-local day pairs are in the archived artifact. This table is illustrative of one matching window/caliper setting, not a predeclared causal hypothesis test. Do not turn the BA-specific means into a pooled 48-day estimate or assume equal matched-event membership across proxies.

**Interpretation and warnings:**
- AZPS retains all 13 event days in this scenario, but the selected historical controls and mean APE contrast vary across A/B/C. This shows *control selection* sensitivity even when coverage is fixed.
- CISO lacks weather/peak/weekday month-constrained one-to-one matches for 8–9 of 17 event days, depending on proxy, so all-day generalization is not supported by selected-pair means.
- BPAT's mean selected contrast changes from negative under A/B to slightly positive under C **at the same caliper**. However, C matches 11 days vs A/B only 8; this is selection/composition dependence, not evidence a particular geography improves forecasting.
- The episode evidence base is especially limited for CISO at this setting: only **one CISO episode is fully matched** under all three proxy choices. That metric is **number of completely matched episodes**, not the number of episodes contributing some matched days.
- The result contrasts are conditional on event membership, historical APE as archived, 2023 eligible-control set and one-to-one assignment; no confidence interval or significance is claimed from the matching run itself.

## Conditional episode statistical robustness work

Script `scripts/c2_e2_real_local_episode_uncertainty.py` and [robustness workflow #47470107720](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47470107720) are being used to obtain episode-equal contrasts, 3,000-replicate **episode** bootstrap percentile intervals and leave-one-episode-out diagnostics *conditional on fixed selected historical pairs*.

An earlier CI [#47464847972](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47464847972) had a successful **test-only** job but its genuine bootstrap/retrieval/upload steps were **skipped** because matching run #47464670127 was still unfinished at its start. Therefore **it is not evidence of a completed empirical bootstrap**. The later run must show execution of source download, real 3,000-draw bootstrap and uploaded artifact before any intervals can be claimed.

Conditional episode bootstrap does not propagate historical Hungarian matching uncertainty, uncertainty of true forecast issue-time vintages, or geography model error; very few matched episodes require *withholding* its intervals.

## Original UTC baseline untouched

This sensitivity intentionally uses **new 48 event BA-local days / 13 episodes**, compared with the old source-frozen **51 UTC event BA-days / 14 episodes**. Historical peak day and P95 definitions, event memberships, proxies' daily hours and matching sample can all differ. None of these contrasts should be presented as a clean within-identical-events effect of UTC-to-local day assignment.

The original UTC-based main Table 1 estimates stay frozen. The EIA archived DF original forecast issuance-time vintage, approved BA footprint/ERA5 A/B/C geographic masks, and official historical reporting-time-zone authority remain unverified. These results establish neither prospective forecast skill nor climate-change causality.
