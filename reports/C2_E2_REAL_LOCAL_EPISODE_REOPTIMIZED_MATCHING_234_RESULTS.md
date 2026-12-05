# C2 E2 — 234 authentic local-episode deletion Hungarian reoptimizations: empirical results

**Source status (2026-12-04 Mountain Time):** [original empirical reoptimization run #47489758809](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47489758809) **completed successfully** including synthetic-only contract tests, original immutable EIA/ERA5 source archive retrieval, reproduction of all 54 original matched APE scenarios, **234 genuine episode-removal Hungarian assignment reoptimizations**, and archival upload. Original real result [artifact #15919174022](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47489758809/artifacts/15919174022), SHA-256 ZIP digest `ecc34b0c83e68f3fd473aeb64c3eb21c238b6a1ad319fddc30bb78067e8f5dd8`.

## Measured results from the original successful job log

| Result | Observed |
|---|---:|
| BA × proxy × window × caliper × excluded-original-episode scenarios | **234** |
| Post-exclusion *reoptimized* mean archived APE signs reversed relative to original full-sample means | **36** |
| Scenarios with ≥1 reassigned 2023 historical control for a remaining event matched under both definitions | **53** |
| Scenarios with ≥1 newly matched remaining 2024 event day compared with frozen original pairs | **62** |
| Original event-day sample | **48** local BA-days |
| Independent event-deletion units | **13** local high-load episodes (CISO 5, AZPS 4, BPAT 4) |
| Genuine daily ERA5 A/B/C exposure records | **3,261**, all SHA-pinned to the real 60-source-batch full-hour audit |

The first four measured numbers are **counts of 234 scenario configurations**, NOT distinct BA-days, unique historical controls, or independent causal effects. A given scenario can have a sign reversal, newly matched event and reassigned control at the same time. Even one sign reversal does not imply a statistically significant forecast-error difference.

## Illustrative adjacent-month, ±2°C and same-weekday/±10% observed peak case

The original fixed-2023-pair LOO summary [independent audit #47479366598](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47479366598) reported **8/9 proxy-by-BA configurations with at least one sign flip** upon deleting one episode. However, when the **Hungarian matching is reoptimized after episode deletion**, the new [original empirical reoptimization run #47489758809](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47489758809) shows:

| BA | Proxy A episode deletions that reverse mean sign | Proxy B | Proxy C |
|---|---:|---:|---:|
| CISO | 0 / 5 | 0 / 5 | 0 / 5 |
| AZPS | 0 / 4 | 0 / 4 | 0 / 4 |
| BPAT | 1 / 4 | 1 / 4 | 1 / 4 |

This comparison reveals sensitivity to **how historical controls are assigned after changes in the event set**. Fixed-pair LOO signs and reoptimized-control LOO signs are different descriptive estimands; reoptimization can recover event days that originally had no unique controls, change selected historical controls, or lose matches. At the illustrative setting, CISO/AZPS did not reverse under full reoptimization, despite fixed-pair reversals in some proxies. BPAT continued to have a reoptimized sign reversal for one episode deletion in each A/B/C proxy.

**Caution:** this is more detailed matching sensitivity, not full statistical matching-selection-adjusted bootstrap. A real inferential procedure would need to re-run matching within independent *episode-cluster* resamples and account for small cluster counts and assignment discontinuities; the new deterministic LOO merely shows what happens in observed 2024 episode removal experiments.

## Verifiability and manuscript safeguards

- The original 60/60 source ERA5 source-date batches and exact hourly target coverage 78,264/78,264 passed real audit [#47459378981](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47459378981).
- The unmodified genuine 48-event/1,039-control local source sample produced original 54 A/B/C matched scenarios and archived APE [#47464670127](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47464670127). All 54 source matched counts, mean APE and exact chosen 2023 control dates were reproduced by the reoptimization program **before** any event deletion.
- Original 54 genuine fixed-matched episode percentile interval results all included zero [#47470872691](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47470872691) and passed independent audit [#47479366598](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47479366598).
- Code `scripts/c2_e2_real_local_episode_hungarian_rematch.py`, reproducible workflow `.github/workflows/c2-e2-real-local-episode-hungarian-rematch.yml`, source-traceable two-file original real rematch artifact above.
- An independent audit `scripts/c2_e2_audit_real_local_episode_rematch.py` and [CI #47489883314](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47489883314) were submitted to check all pair assignments, no historical control reuse, APE means and sign-flip/reassignment counts from the archived CSV. The independent audit [CI #47489883314](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47489883314) **completed successfully**, re-downloaded original empirical reoptimization files, recomputed event-minus-control APE from source pair records, verified unique historical controls and all **234/234** original episode-deletion rematching cells, and independently reproduced **36 sign-flip scenarios, 53 historical-control reassignment scenarios and 62 scenarios gaining matched days**. Independent audit [artifact #15919154058](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47489883314/artifacts/15919154058), ZIP SHA-256 `87039425d5254cfa6ca6522490373546914edaf093348d6d33cdb9cfb14f696c`. Original pair CSV SHA-256 `63c3fed66b599077dfbe84982dba21317131425a9767075331379b49f21b07b2`; source scenario CSV SHA-256 `d372d302f1e124afe6e1f4fe9236bf5d89a1e9dfcd28971a585992fa75f492b8`.

**Scientific admission restrictions:** EIA historical DF original issuance-time vintage remains unverified; official historical BA spatial geography and reporting-zone sources remain unapproved/secondary; the original UTC 51-event/14-episode Table 1 is untouched. No prospective forecast skill, climate causal attribution, matched population-average effect or fully matching-selection-adjusted confidence interval is claimed.
