# C2 E2 — Original episode deletion with reoptimized 2023 controls

The full **252 original episode-exclusion** run passed, including an exact replay
of all **54** original full-cohort A/B/C control assignments before any
deletions. All retained historical controls came from the frozen original
2023 control pool, with no newly invented control dates.

## Reoptimized-vs-fixed matching comparison

| BA | Exclusions | Fixed-pair sign flips | Refitted-pair sign flips | Checks with control reassignment | Checks with newly matchable 2024 event days |
|---|---:|---:|---:|---:|---:|
| CISO | 90 | 16 | 3 | 19 | 37 |
| AZPS | 90 | 21 | 9 | 44 | 18 |
| BPAT | 72 | 21 | 21 | 8 | 0 |
| **Total** | **252** | **58** | **33** | **71** | **55** |

The complete data contain **25** fixed- versus refitted-LOO sign disagreements.
All counts are highly dependent sensitivity checks, not independent
inferential trials. “Check with reassignment” means at least one common
2024 event date selected a different 2023 control.

## Original adjacent-month 2°C scenario

| BA | Mask | Fixed flips | Refitted flips | Summed changed-control assignments over deletions |
|---|---|---:|---:|---:|
| CISO | A | 1/5 | 0/5 | 0 |
| CISO | B | 1/5 | 0/5 | 1 |
| CISO | C | 1/5 | 0/5 | 2 |
| AZPS | A | 2/5 | 0/5 | 6 |
| AZPS | B | 2/5 | 0/5 | 8 |
| AZPS | C | 2/5 | 0/5 | 9 |
| BPAT | A | 2/4 | 2/4 | 1 |
| BPAT | B | 1/4 | 1/4 | 1 |
| BPAT | C | 0/4 | 0/4 | 0 |

## What this does and does not establish

**Descriptive finding:** A substantial fraction of LOO APE sign reversals
under fixed matching are removed when the original constrained one-to-one
historical-control assignment is solved again. AZPS and CISO change more than
BPAT under this design. This is **not** evidence that any mask is better,
that forecast errors have causal climatic determinants, or that the estimate
is statistically significant. The original archived EIA D/DF first-issue
timestamps remain unverified, and source weather spatial proxies are unapproved.

The exercise diagnoses **assignment dependence conditional on the original
2024 extreme-event cohort and 2023 historical controls**. It is not a
resampling-based confidence interval with rematching on each draw and it does
not fix nonrandom event matchability or competing risk selection.

## Source replay and files

- [Actual successful source-locked reoptimized LOO run](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46720511767).
- [Independent synthetic matching algorithm contracts](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46720511671).
- Actual workflow archive: `c2-e2-REAL-14-EPISODE-REOPTIMIZED-LOO-DESCRIPTIVE-UNAPPROVED`, artifact ID `15526628982`.
- Program: `scripts/c2_e2_real_episode_loo_rematch.py`.
- Workflow: `.github/workflows/c2-e2-real-episode-loo-rematch.yml`.
- Source-replay checks include original event/control SHA checks through locked CSV/manifests, exact A/B/C full matching comparison, 51 event BA-days, 14 original episode identities, 252 leave-one-episode-out scenarios and 58 original fixed-pair LOO flips.

Analysis remains retrospective, descriptive and **not model-training eligible**.
