# C2 E2 — Real bootstrap matching decomposition (600 draws × 9 scenarios)

## Verification

Original 2024 frozen cohort: **51 event BA-days / 14 original episodes**, 2023 qualified historical control pool, source-locked A/B/C candidate ERA5. Reference matching: BA, same weekday, adjacent-month, 10% observed peak difference, daily mean temperature ±2°C. All **nine** real-data decompositions completed in [successful run 46737598399](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46737598399) with the [synthetic mathematical invariants also passing in run 46737632646](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46737632646).

Original full-cohort pair assignments and earlier 600-draw bootstrap pilot aggregate metrics were reproduced before output. The original full-cohort matching remains only a **retrospective descriptive** exercise; current spatial candidate geographies are **not approved** as balancing-area boundaries and first-issued EIA D/DF forecasting vintage remains **unverified**.

## Exact ordered decomposition

Let `F` be the fixed-control mean APE contrast on the original matched pseudo-event occurrence set. Let `R` be the refit-control mean on the newly matched pseudo-event occurrence set. Let `H` retain the **F occurrence set**, using R's 2023 historical control for intersection occurrences and F's historical control for F-only occurrences.

Then **R − F = (H − F) + (R − H)**, checked on every nonempty paired draw to `1e-10` absolute precision.

- `H − F` = common matched pseudo-event historical control replacement on the fixed-match denominator.
- `R − H` = residual effect of changed coverage, pseudo-event composition, and denominator.
- These are **order-dependent accounting components, not causal or unique identified effects**. There are only 4–5 unique original extreme episodes per BA; bootstrap repetitions do not produce new real events.

## Observed 600-draw averages

All values in historical event-minus-control EIA D/DF APE **percentage points (pp)**. Averages are across valid paired bootstrap draws (599 for CISO A/B; 600 for all others). Rounding may produce ±0.001 pp apparent sum error.

| BA | Candidate proxy | Historical control substitution H−F (pp) | Coverage / denominator residual R−H (pp) | Total R−F (pp) | Valid draws |
|---|---|---:|---:|---:|---:|
| CISO | A | +0.285098 | +0.206070 | +0.491167 | 599/600 |
| CISO | B | −0.104478 | +0.279152 | +0.174674 | 599/600 |
| CISO | C | −0.269276 | +0.431825 | +0.162549 | 600/600 |
| AZPS | A | +0.011438 | +0.101194 | +0.112632 | 600/600 |
| AZPS | B | −0.012759 | +0.096909 | +0.084149 | 600/600 |
| AZPS | C | −0.032194 | +0.087863 | +0.055669 | 600/600 |
| BPAT | A | +0.002435 | +0.013260 | +0.015695 | 600/600 |
| BPAT | B | +0.158592 | −0.037938 | +0.120654 | 600/600 |
| BPAT | C | −0.046262 | +0.003523 | −0.042739 | 600/600 |

## Matched pseudo-occurrence accounting

The following entries are counts of **draws out of 600**, not original event days, and a draw can contain gains and losses simultaneously.

| BA | Proxy | Draws with changed common-event controls | Draws with gained matched pseudo-occurrences | Draws with lost matched pseudo-occurrences | Draws with no common match |
|---|---|---:|---:|---:|---:|
| CISO | A | 174 | 190 | 388 | 1 |
| CISO | B | 255 | 190 | 386 | 1 |
| CISO | C | 422 | 308 | 538 | 0 |
| AZPS | A | 578 | 0 | 393 | 0 |
| AZPS | B | 578 | 0 | 393 | 0 |
| AZPS | C | 578 | 0 | 393 | 0 |
| BPAT | A | 471 | 0 | 455 | 0 |
| BPAT | B | 346 | 0 | 455 | 0 |
| BPAT | C | 159 | 0 | 545 | 0 |

**Interpretation:** In CISO-B/C the historical-control substitution component is negative, while the coverage residual is larger and positive, reversing the total direction. AZPS's three masks show comparatively small historical-control substitution contributions alongside positive coverage residuals. BPAT-B is an example where the positive substitution component exceeds a negative coverage residual. These statements describe the actual, selected matched-only dataset **under this ordered decomposition**, not contributions to a climate-causal mechanism.

**Why the estimand is not stable:** Original fixed matches may repeat the same historical control when an original event episode is drawn multiple times. Reoptimized matching enforces distinct control dates per replicate. Thus substitution, loss of matchability, changes in matched denominators and constraint differences are entangled. Neither an APE average shift nor a percentile range here demonstrates bias reduction or statistical significance.

## Evidence and reusable artifacts

- [Verified 600-draw pilot results](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46730142171), paired reference archive.
- [Verified decomposition run](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46737598399); artifact `15536058354`, SHA-256 `54c3436eed09da81ce73b1e737ea14ec2806b213d24862c4d7c897a7ce6ef111`.
- [Successful synthetic decomposition contracts](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46737632646).
- Code: `scripts/c2_e2_bootstrap_matching_decomposition.py`; workflow `.github/workflows/c2-e2-bootstrap-matching-decomposition.yml`.
- Prior calculation protocol: `reports/C2_E2_BOOTSTRAP_MATCHING_DECOMPOSITION_PROTOCOL.md`.

## Next scientific validation steps

Before promoting any inferential results to main-text hypothesis tests, first compare algorithms on a **shared pseudo-event occurrence set** with a **common control-reuse rule**; explicitly report gain/loss counts separately. Then repeat the decomposition in both orders to characterize path dependence. Keep the small unique event count, unapproved spatial geometry, and unverified first issuance D/DF in all Results and Discussion statements. Do not characterize this analysis as genuine future climate stress projection, operational forecast validation, or model-ready PyPSA load attribution.
