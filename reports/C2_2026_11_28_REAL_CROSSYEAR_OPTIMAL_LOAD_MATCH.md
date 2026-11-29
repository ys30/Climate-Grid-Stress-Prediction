# C2 E2 — Real 2024 persistent-demand event matching against 2023/2024/2025 original EIA D/DF

**Executed locally Nov 28 2026, Mountain time.** This report records a new independent experiment from **four already SHA-verified GitHub Actions original source ZIPs** (successful run IDs 46220439920 2023, 46214863954 and 46217893153 2024, 46220056737 2025). Exact source ZIP SHA-256 values and all input/analysis files are available in the independently generated downloadable archive `C2_E2_2024_CrossYear_Optimal_Matching_Independent.zip`, SHA-256 `37a78f457f21f8b3003289123fd03f7d4a64bf1dc780415200925c25333ed244`. **These matching results were NOT run in GitHub Actions**; they were computed locally and **7/7 local regression tests passed**.

## Research design

Retain completely unchanged the original real 2024 BA-specific full-observed-D in-sample P95 persistent event cohort: **CISO 5 episodes / 17 days, AZPS 5 / 16, BPAT 4 / 18**. Do not analyze SRP, which lacks complete 2024 observed D and whose 2023 source fails the original >=350 good-day annual gate. Require each control day to have 24 finite positive UTC pairs D/DF, no hourly DF/D outside **[0.5,2]**, and observed daily peak **below the BA's descriptive 2024 P95** (a consistent event-free reference definition). Three non-overlapping comparator policies: (1) **within 2024**, (2) **2023 only**, and (3) **2023+2025**. An event day can use a control only from the **same BA and calendar month** with relative observed-peak difference <=5/10/20%. Perform **global max-cardinality then min-total-peak-gap 1:1 Hungarian assignment**, no reuse of controls; keep all unmatched original event dates in output. The matching pool for 2025 is retrospective and **must not be interpreted as information available in 2024**.

Outcome is scale-normalized historical daily-maximum error APE: `100*abs(max(DF)-max(D))/max(D)`. Report matched-day contrasts and equal-**complete-original-episode** contrasts separately. Intervals are 10,000 resamples of whole fully matched episodes within BA, not independent-day bootstrap; there are just 2–5 complete events, so these 95% percentile intervals are only exploratory and not adequately calibrated for inference. No weekday, observed weather or forecast issue-time vintage matching; realized-demand selection is noncausal.

## Authentic results at ±10% load caliper

| BA | Control pool | Eligible control days | Matched / original event days | Fully matched episodes | Matched-day event-minus-control APE (pp) | Equal-full-episode mean (pp) | Exploratory full-episode bootstrap interval (pp) |
|---|---|---:|---|---|---:|---:|---|
| CISO | 2024 | 344 | **12/17** | 4/5 | **−1.403** | −0.456 | [−2.539, +1.461] |
| CISO | 2023 | 353 | **12/17** | 4/5 | **−0.021** | +0.536 | [−0.821, +2.477] |
| CISO | 2023+2025 | 708 | **14/17** | 4/5 | **+1.187** | +0.738 | [−1.600, +3.077] |
| AZPS | 2024 | 346 | **16/16** | 5/5 | −0.599 | −0.184 | [−1.320, +1.101] |
| AZPS | 2023 | 340 | **16/16** | 5/5 | −0.087 | +0.396 | [−1.574, +2.282] |
| AZPS | 2023+2025 | 669 | **16/16** | 5/5 | −0.685 | +0.027 | [−2.005, +2.009] |
| BPAT | 2024 | 347 | **12/18** | 3/4 | +0.375 | +0.113 | [−1.343, +1.137] |
| BPAT | 2023 | 347 | **11/18** | 2/4 | −0.519 | −1.559 | [−2.683, −0.436] **only 2 clusters; do not infer statistical significance** |
| BPAT | 2023+2025 | 677 | **13/18** | 3/4 | −0.097 | −0.794 | [−2.683, +0.476] |

**Crucial interpretation:** CISO's optimized 2024 same-month matched coverage is **12/17**, compared to **8/17** using the earlier *greedy* within-2024 algorithm. This improvement is not purely a cross-year effect: **assignment is now optimized and control eligibility harmonized**. Holding the optimized method fixed, adding 2023+2025 control days raises CISO 12→14 and BPAT 12→13, while AZPS remains 16/16. Yet CISO's **matched-day contrast changes sign** from −1.403 pp (2024) to +1.187 pp (2023+2025), evidencing serious comparator-year sensitivity, not a stable causal event effect. In most settings whole-event bootstrap intervals span zero; BPAT 2023 only has 2 full episodes and is especially uninformative regardless of its numerical interval.

## Reproduction/validation boundaries

The independent Python `c2_crossyear_support.py` uses SciPy `linear_sum_assignment`, plus the unchanged prior SHA-verifying 2024 source loader `c2_2024_event_month_audit.py`. The accompanying `test_c2_crossyear_support.py` passed **7/7** tests for 2024 source quality flags, cohort cardinality, SRP 2023 exclusion, within-month/no-repeat/caliper compliance, monotone counts, a greedy-counterexample optimal assignment, reproducible bootstrap seed, and rejection of tampered original source ZIP. Full output: `summary.csv` (27 BA×pool×caliper), `episodes.csv`, `pairs.csv`, `method.json`, and SHA manifest. Package includes all **four original authentic Actions ZIPs**, not externally synthesized values.

**What this does not show:** no original issue-time DF vintage certification; no valid identification of persistence effects conditional on magnitude; no matched weather, weekday or forecast-system regime; no prospectively frozen event threshold (2024 original in-sample P95 still used). Expanding comparator years adds year confounding, especially when using *future 2025 data* for 2024 comparisons. Next improvement should use **past-only years and season/weekday constraints**, examine caliper sensitivity, and increase actual observed event episodes before any statistical claim.
