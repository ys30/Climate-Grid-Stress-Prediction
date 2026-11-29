# C2 E2 — Verified 2023-only seasonal-window common-support sensitivity for 2024 persistent high-load events

**Date:** 2026-11-29 (Mountain). **Independent local real-data execution;** not a claim of new GitHub Actions full-source data retrieval. Results from three previously SHA-pinned genuine EIA-930 original GitHub Actions ZIPs.

## Source and method

- Real 2023 four-BA EIA source from **successful 2023 job** in [Actions run 46220439920](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46220439920), original artifact ZIP SHA `bbcb4f280ccbf9ff1ee59b8ede39ecf6d73ecb7bbde259cd3244a2a6bcbeaf03`.
- CISO real 2024 original hourly D/DF from [46214863954](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46214863954), ZIP SHA `bd300b907d061bda863c5e2da0b24c653eae7e4de214a656f6aab71f81379d4b`.
- AZPS and BPAT real 2024 source from [46217893153](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46217893153), ZIP SHA `e38e2a0ea98b30f7f4da755d13b8ffb4b5dc8754bad71e7197143457172bf0a5`.
- Events unchanged: observed-2024 **in-sample** individual-BA P95 of actual daily-peak D, >=2 consecutive UTC days, **CISO 5 episodes/17 days, AZPS 5/16, BPAT 4/18**. Complete 2024 actual D required; hence **SRP excluded**.
- Eligible 2023 controls had full 24h positive D/DF pairs, hourly `0.5 <= DF/D <= 2` sensitivity filter, daily peak **below** the BA-specific original 2024 descriptive P95, and year 2023 only. **2023 SRP is below minimum annual 350-day data admission and never used.** The original source SHA was independently checked before deriving the standardized daily control CSVs.
- Tested three calendar windows: `same_month`, `adjacent_month` (±1 calendar month with year-wrap), `calendar_quarter` (Q1/Q2/Q3/Q4). Three weekday rules: `any_day`, `weektype` (weekday vs weekend), `exact_weekday`; three peak magnitude calipers **5%, 10%, 20%**, measured as `abs(peak_control/peak_event - 1)`. **81 BA × window × calendar rule × caliper scenarios**.
- For each scenario, maximum-cardinality then minimum-total relative peak-distance **optimal 1:1** matching with **no reused control dates**. Retain all original event days in denominators. Categorize every event date as matched, **no candidate**, or **eligible candidates but control competition**. Report the number of entire original episodes where every event day received a unique control. Sensitivity comparisons with widened windows should not be interpreted as causal estimates because matching across different seasonal weather regimes introduces additional confounding.

## Main finding: strict same-weekday, ±10% actual peak

| BA | Window | Matched/original dates | No candidate | Control competition | Fully matched original episodes |
|---|---|---:|---:|---:|---:|
| CISO | same month | **6/17** | 7 | 4 | 2/5 |
| CISO | ±1 month | **8/17** | 5 | 4 | 2/5 |
| CISO | same calendar quarter | **10/17** | 3 | 4 | 2/5 |
| AZPS | same month | **11/16** | 2 | 3 | 3/5 |
| AZPS | ±1 month | **16/16** | 0 | 0 | 5/5 |
| AZPS | same calendar quarter | **16/16** | 0 | 0 | 5/5 |
| BPAT | same month | **6/18** | 12 | 0 | 1/4 |
| BPAT | ±1 month | **12/18** | 6 | 0 | 3/4 |
| BPAT | same calendar quarter | **11/18** | 7 | 0 | 2/4 |

**Key interpretation:** More flexible *past-only* seasonal windows recover significant eligible controls for AZPS and BPAT, but CISO still has at most **10/17** strictly matched event days and only **2 complete episodes** even in the quarter window. BPAT adjacent-month matching can outperform fixed quarters because **±1 month crosses calendar-quarter boundaries**. There is no single window that guarantees common support across BAs. Increased support from borrowing different months risks different temperatures, solar, load dispatch and operator regime conditions; coverage improvements must not be mistaken for better causal identification.

## Source code, verification and output

- New independently verified CSV-input CLI committed to GitHub: [`scripts/c2_e2_season_window_diagnostic.py`](../scripts/c2_e2_season_window_diagnostic.py), which consumes preverified `event_2024_verified.csv` and `controls_2023_verified_qc.csv` and writes scenario and event-date status tables. It **does not** silently download or certify raw EIA itself.
- New [synthetic regression tests](../tests/test_c2_e2_season_window_diagnostic.py) cover wrapped-year adjacent months, differences between quarter and adjacent windows, weekday matching, unique-control assignment, denominator retention and monotone coverage when extending month to adjacent-month.
- An independent original-ZIP source-driven analysis (`c2_season_window_support.py`) ran locally; **7/7 source-driven local tests passed**, and the CSV-input GitHub CLI's **all 81 scenario match counts exactly reproduced** those original-source-driven runs. ZIP includes three original source ZIPs, both source modules, prior loader chain, local tests, standardized event/control inputs, detailed 81-scenario `summary.csv`, 4,131 date/scenario records in `event_days.csv`, `episodes.csv` and method metadata. Full ZIP SHA-256 `8562d7db7d8a91feef14727b18a44ba85a8c458a2f82c46f06a2f3aef2ce590c`.
- Scientific limits: the 2024 episode P95 is **still chosen from 2024 realized demand**, not a prior-period frozen threshold. EIA historical reported DF is **not independently verified to be original issue-time vintage**. Only 2023 controls have been used; no contemporaneous meteorological data, holiday flag or calibrated episode-level causal inference in this step. Window scanning is sensitivity analysis, **not an opportunity to choose the apparently favorable effect**.

**Next substantive research step:** add actual ERA5/hourly thermal/humidity/extreme-weather covariates to all BA/year candidate days, then independently test weather common support while holding calendar windows pre-specified; consider more years of pre-2024 valid D/DF controls and use prior-only D threshold training with documented missingness policy.
