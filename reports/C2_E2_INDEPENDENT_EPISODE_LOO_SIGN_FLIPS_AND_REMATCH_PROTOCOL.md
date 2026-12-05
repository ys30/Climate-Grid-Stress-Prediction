# C2 E2 — independently audited event LOO sign sensitivity and source-locked Hungarian reoptimization

**2026-12-04 verification checkpoint (late Mountain Time).**

## Independent actual archived statistical audit passed

[Original empirical local episode bootstrap + fixed-pair LOO #47470872691](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47470872691) **completed all genuine source download, numerical 3,000-replicate bootstrap, 234 LOO diagnostics and artifact-upload steps**. This is distinct from earlier green CI #47464847972 where empirical work was skipped. Its original ZIP artifact: [15912614950](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47470872691/artifacts/15912614950).

[Independent real-source CSV replay audit #47479366598](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47479366598) **successfully downloaded the original empirical archive, verified 54 unique scenario identities, all 234 unique local-episode deletion rows, SHA-256 on source CSVs, original matching labels, accounting and sign-flip flags**. Independent JSON audit artifact: [15918386375](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47479366598/artifacts/15918386375).

- **54/54** conditional episode-bootstrap 95% intervals include zero.
- **234/234** fixed-original-matching leave-one-episode-out records pass audit, with **13 2024 source-local extreme-load episodes** distributed CISO 5, AZPS 4, BPAT 4.
- The baseline has **48 2024 BA-local event days**, **1,039 past-only 2023 historical eligible controls**, **3,261 source-verified real A/B/C BA-local ERA5 daily temperatures**, and 54 Hungarian match windows/scenarios. See [complete original hourly audit #47459378981](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47459378981) and [real matching #47464670127](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47464670127).

### Verified event deletion sign flips, selected day-weighted APE, adjacent months ±2°C

| BA | Original local episodes | A proxy | B proxy | C proxy |
|---|---:|---:|---:|---:|
| CISO | 5 | 1/5 excluded episodes flip sign | 1/5 | 1/5 |
| AZPS | 4 | 1/4 | 0/4 | 1/4 |
| BPAT | 4 | 1/4 | 1/4 | 1/4 |

In **8/9** representative BA/proxy scenarios, at least one excluded 2024 high-load episode reverses the original sign of the *selected-day mean archived APE difference* (2024 event minus matched 2023 control). All nine counts were directly read from the original successful independent audit JSON; the original success derives from real source CSVs, not synthetic tests.

This is a **fragility indicator**, not evidence of statistically significant differences or causality. Fixed-pair deletion leaves the remaining historical controls assigned exactly as under the full original event set. The LOO sign flip should not be interpreted as a study-level sensitivity to changing the spatial proxy independent of matched membership or episode duration.

## Reassignment-aware episode deletion: real empirical workflow submitted

A stricter complementary sensitivity `scripts/c2_e2_real_local_episode_hungarian_rematch.py` and [source-pinned CI #47489758809](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47489758809) were submitted for **13 source-local episode deletions × 18 BA/proxy/month-window/temperature-caliper scenarios = 234 genuine historical Hungarian reoptimizations**.

For every deleted local episode, the script:

1. Validates the complete original authentic EIA 2024 high-load event roster, 2023 past-only controls, all 3,261 actual BA-local ERA5 A/B/C exposures and frozen full-sample matching results.
2. Verifies the unchanged original Hungarian source match selection and numerical event-minus-control APE against the **actual** published 54-cell artifact before any changed assignment.
3. Removes **all event BA-days belonging to one selected persistent extreme-load episode**, retains the frozen 2023 eligible historical-control pool and same weekday, observed peak ±10%, same/adjacent month, genuine ERA5 2/4/6°C calipers.
4. **Re-runs** the original Hungarian assignment on the remaining event dates rather than freezing historical pair identities; checks each 2023 control is used no more than once per scenario.
5. Saves full-source scenario-wise original, fixed-pair deleted and reassigned deleted mean APE contrasts; newly matched/lost event counts; changed historical controls for remaining common event dates; full event/control reassigned pair membership and a negative scientific admission manifest.

At this checkpoint, the new actual empirical rematching job was **queued**. No number of reoptimized sign flips or matched-control reassignments is asserted until the job executes successfully and produces its own archived CSV artifacts. Synthetic code contracts are not scientific results.

## Scientific and manuscript gates

The **source-frozen original UTC 51 event BA-days / 14 UTC episodes / Table 1** are unchanged. The local 48-event/13-episode definition is different by construction; compare as robustness descriptions, not fixed-sample causal time boundary effects. The original EIA DF issue-time vintage, true historical official BA operating footprint and reporting timezone remain unverified. All current results are exploratory retrospective historical matching, and no prospective model skill or causal climate attribution can be claimed.
