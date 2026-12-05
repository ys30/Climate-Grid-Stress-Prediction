# C2 E2 — SOURCE-VERIFIED LOCAL EVENT-CLUSTER BOOTSTRAP: 54/54 INTERVALS SPAN ZERO

**Date:** 2026-12-04. **Evidence:** GitHub Actions [#47470872691](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47470872691) was audited at the **job-step level**: successful original source-matched event/control artifact retrieval, real 3,000-replicate episode bootstrap, fixed-matched-pair leave-one-local-episode-out calculations, and successful artifact upload. Full empirical archive: [artifact 15912614950](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47470872691/artifacts/15912614950), ZIP SHA-256 `daec75320308a4ab195bd56abc56c810d281f5a7768ccb8d923639b7630fd9b9`.

This **supersedes** an earlier green but empirically skipped run [#47464847972](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47464847972). That earlier run has **no** empirical bootstrap evidence. The current run has executed and archived actual statistical results.

## Actual episode-level results, 2024 BA-local events compared with 2023 historical controls

All 54 scenarios = 3 BAs × A/B/C original candidate ERA5 proxies × same/adjacent month × 2/4/6°C mean temperature matching tolerance. Actual original-source 2023/2024 local BA-day temperature coverage is complete (3,261 rows; all 78,264 required BA×proxy×hours), and real one-to-one Hungarian matched pairs were validated by [run #47464670127](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47464670127). Bootstrap resamples **2024 source-local high-load episodes**, not individual event days. The original local cohort is 48 BA-event days / 13 episodes across 3 BAs (CISO 17/5, AZPS 13/4, BPAT 18/4).

### Illustrative adjacent-month, same-weekday, ±10% actual peak, ±2°C matching scenario

| BA | Proxy | Selected matched days | Participating matched episodes | Day-weighted APE pp | Episode-equal APE pp | Conditional cluster-bootstrap 95% percentiles pp |
|---|---|---:|---:|---:|---:|---|
| CISO | A | 8/17 | 4/5 | +1.009 | +0.798 | [−1.138, +3.292] |
| CISO | B | 8/17 | 4/5 | +1.009 | +1.186 | [−1.608, +3.762] |
| CISO | C | 9/17 | 4/5 | +0.384 | +0.459 | [−1.138, +3.181] |
| AZPS | A | 13/13 | 4/4 | −0.713 | +0.118 | [−1.693, +1.930] |
| AZPS | B | 13/13 | 4/4 | −0.476 | −0.234 | [−1.498, +1.857] |
| AZPS | C | 13/13 | 4/4 | −0.910 | −0.422 | [−1.517, +0.674] |
| BPAT | A | 8/18 | 4/4 | −0.570 | −0.934 | [−2.337, +0.469] |
| BPAT | B | 8/18 | 4/4 | −0.570 | −0.934 | [−2.337, +0.469] |
| BPAT | C | 11/18 | 4/4 | +0.087 | −0.153 | [−0.765, +0.463] |

All nine cells' intervals include zero. The original empirical bootstrap log reports **54/54 conditional bootstrap intervals including zero** and **0/54 withheld**. The real process additionally produced **234 leave-one-local-episode-out** rows (13 event episodes × 18 matching scenario combinations). These are fixed-matched-pair diagnostics; source jobs alone do not reveal how many of these LOO removals flip the selected day-weighted sign, so no numerical LOO sign-flip count is asserted here.

**Important distinction:** `fully_matched_episodes` in the 54-row historical matching table is **not** `episodes_with_matches` used by the bootstrap. For the 2°C adjacent-month scenario, CISO has 4 participating matched episodes but only 1 fully matched; BPAT has 4 participating episodes but 2 or 3 fully matched under A/B vs C. Calling the number of participating episodes the number of completely covered episodes would be erroneous.

### Interpretation

- **No robust direction demonstrated:** all 54 conditional 95% bootstrap intervals contain zero. This is not proof of zero effect or an inferential non-inferiority test. Strictly speaking, whether a posterior or repeated-sampling interval contains zero is not by itself sufficient to characterize all inferential properties.
- **Event weight matters:** AZPS-A's matched-day weighted contrast is −0.713 pp, but equal weighting of its four contributing episodes gives +0.118 pp. BPAT-C changes from +0.087 pp by day to −0.153 pp by episode. Differences show event-duration weighting and matched-pair selection sensitivity rather than a reproducible directional forecast effect.
- **Very few independent episodes:** CISO has 5 original local event episodes and AZPS/BPAT only 4 each, so 3,000 bootstrap draws do not manufacture independent information. Cluster-percentile intervals are exploratory conditional summaries, not fully calibrated population-level confidence intervals.
- **Fixed matched controls:** bootstrap and LOO use the historical Hungarian pair assignment from each matching scenario and do not rerun matching within resamples. Matching selection uncertainty, historic BA operational geography uncertainty and original day-ahead DF issued-vintage uncertainty are excluded.

## Reproducibility safeguards

- True-source episode artifact runs [#47470107720](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47470107720), [#47470516153](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47470516153), and [#47470872691](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47470872691) each completed real empirical processing. For publication, prefer a single pinned source artifact such as **#47470872691 / 15912614950** and avoid mixing different run outputs or random draws without noting them.
- New independent audit script `scripts/c2_e2_audit_real_local_episode_uncertainty.py` revalidates the **actual archived 54 bootstrap + 234 LOO rows**, checks full 13-episode coverage, finite interval endpoints, zero inclusion, source CSV SHA and sign-flip labels. [Real source artifact re-audit workflow](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/workflows/c2-e2-audit-empirical-local-episode-uncertainty.yml) has been submitted, **but is not claimed complete** until its separate CI job succeeds with an uploaded result.
- Original UTC Table 1 consists of a **different** frozen 51-event/14-episode UTC-day study, unaffected by the new 48-event/13-episode local-day exploratory sensitivity.

**Scientific admission:** all evidence here concerns archival EIA DF APE matching conditional on original source selection. Original first-issued EIA DF forecast vintage remains unverified; A/B/C geographic masks are non-operational proxies; PUDL/BA reporting-zone metadata remain secondary; no prospective forecasting-skill or causal weather/climate inference has been established.
