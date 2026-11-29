# C2 E2 — Why does past-only peak-demand matching fail? Distinguishing structural non-overlap from control competition

**Locally executed 2026-11-28 Mountain / 2026-11-29 UTC.** This report is independent reproduction using **original genuine GitHub Actions source ZIPs**, not simulated results and not a new GitHub CI execution.

## Reproducibility and source provenance

Exact source ZIPs:
- **2023 four BA** successful 2023 **job** within [run 46220439920](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46220439920), ZIP SHA-256 `bbcb4f280ccbf9ff1ee59b8ede39ecf6d73ecb7bbde259cd3244a2a6bcbeaf03`;
- **CISO 2024** [run 46214863954](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46214863954), ZIP SHA-256 `bd300b907d061bda863c5e2da0b24c653eae7e4de214a656f6aab71f81379d4b`;
- **AZPS/BPAT 2024** [run 46217893153](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46217893153), ZIP SHA-256 `e38e2a0ea98b30f7f4da755d13b8ffb4b5dc8754bad71e7197143457172bf0a5`.

SHA-locked original input is read and the 2024 true independently fully observed D-only persistent event cohorts are preserved unchanged: **CISO 5 episodes/17 days; AZPS 5/16; BPAT 4/18**. SRP excluded for incomplete observed 2024 D and inadequate 2023 BA-year source admission. Events are the *retrospective* 2024 in-year observed-D P95 episode definition, and 2023 controls must have complete positive hourly D/DF, pass hourly DF/D [0.5,2] sensitivity, be below the original 2024 BA descriptive P95, and share the BA and calendar month. The global assignment maximizes number of **distinct** event-control pairs before minimizing peak gap. Examine 5, 10 and 20% calipers and three weekday constraints.

## New **mechanistic** common-support decomposition

For each original event date, enumerate the number of eligible control **edges** before any 1:1 assignment, then classify the outcome exactly once:

1. `matched`: assigned a distinct qualifying control via max-cardinality/minimum-gap global assignment.
2. `no_candidate`: zero controls meet the requested BA/month/calendar/peak-caliper constraints **even if controls could be reused**. This is *structural lack of empirical support* for that date, not an optimizer failure.
3. `competition_no_unique_control`: at least one eligible control edge exists, but a unique 1:1 assignment cannot cover this event in the global maximum-cardinality solution. This measures scarcity of distinct candidates and competing assignments; which individual date is left out can depend on globally optimal tie-breaking.

Each original event date is retained in the denominator. All 27 BA×rule×caliper scenarios were recomputed using genuine source archives. At **±10%**:

| BA | Same-month control restriction | Original event days | Matched | No eligible control | Distinct-control competition |
|---|---|---:|---:|---:|---:|
| **CISO** | peak only | 17 | **12** | **5** | 0 |
| CISO | peak + weekday/weekend | 17 | **10** | **5** | 2 |
| CISO | peak + exact weekday | 17 | **6** | **7** | **4** |
| **AZPS** | peak only | 16 | **16** | 0 | 0 |
| AZPS | peak + weekday/weekend | 16 | **14** | 0 | 2 |
| AZPS | peak + exact weekday | 16 | **11** | **2** | 3 |
| **BPAT** | peak only | 18 | **11** | **7** | 0 |
| BPAT | peak + weekday/weekend | 18 | **8** | **8** | 2 |
| BPAT | peak + exact weekday | 18 | **6** | **12** | 0 |

The necessary identity **matched + no_candidate + competition = original event days** was verified for every BA/rule/caliper. A genuine result is that **CISO and BPAT fail mainly from zero eligible historical controls**, especially under exact weekday matching. Better assignment cannot repair zero-edge events. AZPS has more overlap, with a greater contribution from scarce unique controls once weekday is constrained.

**Interpretation:** The prior observed matching deterioration is not solely a coding/optimization issue. It is a common-support / positivity problem for extremely high observed load given calendar and magnitude restrictions; the 2023 archive simply does not offer sufficient analog days for certain 2024 events. This is a necessary empirical design restriction, **not proof of an intrinsic climate effect, systematic forecast failure, or causal non-identification theorem beyond the specified matching design**.

## Tests and outputs

Ran **5/5 local unit tests**: complete original-day partition in genuine 2023/2024 source; no candidate vs competition synthetic distinction; weekday/weekend filter logic; global no-replacement property; and known original CISO/BPAT match counts. The downloadable package `C2_E2_2024_Past_Only_Common_Support_Failure_Diagnosis.zip` contains the new executed `c2_match_support_decomposition.py`, test source, exact three earlier executed analysis modules, original SHA-checked 2023 and two 2024 Actions ZIPs, `overlap_failure_summary.csv` (27 scenarios), `every_event_day_diagnostic.csv` (153 original-event-date/scenario records), and `method.json`; archive SHA-256: `e98f3d7f207266c26f03aed934327fb39bcbf86e6be0f96068ea82447db64a91`.

**Next step:** prospective design requires more **past-only** trustworthy D/DF years, and should assess which missing matches reflect magnitude/calendar and which persist after allowing alternative *predeclared* season windows. Original 2024 event P95 still uses evaluation-year outcomes; original historical EIA reported DF vintage is not independently verified; neither weather nor weekday-specific operator forecasting system regime is yet controlled.
