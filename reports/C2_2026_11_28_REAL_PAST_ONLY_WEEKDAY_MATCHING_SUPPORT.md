# C2 E2 — Prior-year-only (2023) demand-matched controls with weekday sensitivity for 2024 episodes

**Executed on actual EIA-930 D/DF, 2026-11-28 US Mountain.** Independent local analysis; no new GitHub Actions workflow is claimed. This is a follow-up to [global 2023/2024/2025 control-pool matching](C2_2026_11_28_REAL_CROSSYEAR_OPTIMAL_LOAD_MATCH.md).

## Preverified source boundaries

The original files used and byte hashes, checked **again** during this run:
- Official EIA 2023 CISO/AZPS/BPAT source in GitHub 2023 successful **job** [run 46220439920](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46220439920), original ZIP SHA-256 `bbcb4f280ccbf9ff1ee59b8ede39ecf6d73ecb7bbde259cd3244a2a6bcbeaf03`.
- CISO 2024 successful [run 46214863954](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46214863954), ZIP SHA-256 `bd300b907d061bda863c5e2da0b24c653eae7e4de214a656f6aab71f81379d4b`.
- AZPS/BPAT 2024 successful [run 46217893153](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46217893153), ZIP SHA-256 `e38e2a0ea98b30f7f4da755d13b8ffb4b5dc8754bad71e7197143457172bf0a5`.

2024 original observed full-year D-based **retrospective, within-year** P95 persistent-event definitions (unchanged): CISO 5 episodes / 17 days; AZPS 5/16; BPAT 4/18. SRP excluded because 2024 full-year actual D is incomplete and 2023 SRP fails 350-day annual admission. **No 2025 future-year controls allowed** in the current experiment.

## Strict 2023-only global optimized 1:1 matching

Controls are from **2023 only** for the corresponding BA and *same calendar month*; each must be an original 24-hour positive D/DF paired day, pass the hourly `DF/D` sensitivity range [0.5,2], and have an actual daily peak lower than that BA's **retrospective 2024** descriptive P95. Maximize 1:1 matches within the selected caliper (5%, 10%, 20% relative observed peak), then minimize total actual-demand relative gaps globally (Hungarian assignment); control days cannot be reused. Three increasing weekday constraints:
1. `month_peak`: same BA and month, demand caliper only.
2. `month_weektype_peak`: additionally both weekday or both weekend.
3. `month_weekday_peak`: additionally exact same day of week.

**Note on temporal logic:** 2023 controls precede 2024 events, but the **2024 P95** defining events and excluding high 2023 controls is still an in-year descriptive threshold: this analysis is *not* yet a fully pre-2024 prospectively frozen event experiment.

## Actual 10% demand caliper results

| BA | Additional calendar condition | Original 2024 event dates | Matched event dates | Entire original events matched | Mean observed peak gap | Day-weighted APE contrast (pp) | Equal-complete-event contrast (pp) |
|---|---|---:|---:|---:|---:|---:|---:|
| CISO | month | 17 | **12** | 4/5 | 7.20% | −0.021 | +0.536 |
| CISO | month + weekday/weekend | 17 | **10** | 3/5 | 6.99% | +0.619 | +1.442 |
| CISO | month + exact weekday | 17 | **6** | 2/5 | 5.36% | +1.351 | +2.782 |
| AZPS | month | 16 | **16** | 5/5 | 6.72% | −0.087 | +0.396 |
| AZPS | month + weekday/weekend | 16 | **14** | 3/5 | 6.84% | −1.937 | −3.934 |
| AZPS | month + exact weekday | 16 | **11** | 3/5 | 6.37% | −1.098 | +0.467 |
| BPAT | month | 18 | **11** | 2/4 | 7.20% | −0.519 | −1.559 |
| BPAT | month + weekday/weekend | 18 | **8** | 1/4 | 6.52% | −0.416 | −2.683 (only 1 full episode) |
| BPAT | month + exact weekday | 18 | **6** | 1/4 | 5.87% | −0.370 | −2.683 (only 1 full episode) |

**Key result:** introducing weekday constraints worsens overlap dramatically even before matching the weather. CISO's matched days **12→10→6**, AZPS **16→14→11**, BPAT **11→8→6**. This makes an exact-weekday-conditioned persistence-effect estimate practically unsupported. Matched-day means also move with selection, so neither direction nor magnitude is robust.

## Uncertainty and refusal to infer from too few clusters

For each design, the original 2–7 or 9-day episode remains intact; an episode qualifies as **complete** only when *every* event day has a distinct valid control. Whole-episode 10,000-resample percentile intervals are emitted only if >=2 complete episodes; with **2–5 clusters**, these are *exploratory*, and no interval should be cited for BPAT's one complete episode when weekday constraints apply. For example, 10% month-only CISO equal-event contrast +0.536 pp with exploratory interval [−0.821,+2.477]; AZPS +0.396 [−1.574,+2.296]. Requiring weekday/weekend makes AZPS contrast −3.934 with an unstable interval [−14.640,+3.828] based on only 3 complete events. This is a **common-support and sensitivity diagnosis**, not statistically calibrated evidence of a behavioral effect.

**Additional limitations:** EIA historical reported `DF` is not proven original issue-time vintage. Demand-matching on realized peak and post-outcome 2024 event definition preclude causal claims. No ERA5, weather forecast at issue time, holiday or dispatch/forecast-vintage covariates yet. Matches are **no reuse** and selected via actual demand, not an ex-ante common-support design. A one-year historical comparator may have different forecast systems or climate regimes.

## Independent run and reproducibility

The companion downloadable ZIP includes all three SHA-checked original Actions archives, exact previously executed 2024 source and 2023 controls loaders, the new `c2_past_only_weekday_match.py`, **8/8 passing** local tests, and full tabular outputs: `summary.csv` (27 BA × rule × caliper rows), `episodes.csv` (all original episodes × settings) and `matched_and_unmatched_days.csv` (all original event dates × settings), along with method JSON.

**Next best test** is not to loosen overlap until the desired result appears; instead, use additional *past-only* historical years with stable quality checks, independently obtain weather/hazard information and explicitly report effective event count after applying matching constraints. A prospectively frozen training-period P95 cannot be claimed until observed-D missingness is addressed.
