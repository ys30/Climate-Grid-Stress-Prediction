# C2 E2 — Verified two-order bootstrap decomposition and common occurrence historical control sensitivity

## Verification and error-resolution record

Source-locked original events: **51 historical 2024 BA-event days / 14 original extreme episodes**; historical controls: frozen 2023 qualified BA-days; source-verified candidate ERA5 spatial proxies A/B/C (not approved as actual BA service-area exposures).

The original [two-order real-source run 46740050183](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46740050183) failed **only at CSV output** because the first row happened to be an unmatched bootstrap draw with fewer fields than later valid draws. The script's `write_csv` fieldnames were repaired to use the union of fields in **all rows** (commit `333360d4`), and a regression test covering both row orderings was added (commit `fa609f01`). The repaired [real-data run 46743943035](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46743943035) and [synthetic contracts 46743982518](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46743982518) both **passed**. Real artifact ID: `15538774663`; ZIP digest SHA-256 `c7b669e0a3684f4b35f5a49fc1852341542949c6508b9a366852d02793c40f73`.

The run successfully replayed all **nine** previously frozen matching scenarios, the original 600 cluster draws per BA/proxy (same seed), the fixed-vs-refitted matched-day counts, duplicate original event pseudo-occurrence counts, and previous *forward* decomposition estimates. It checked the **forward, reverse, and symmetrized** identities per valid replicate.

## Actual mean bootstrap decomposition values

The total is **R − F**, the mean of the paired draw-level event-minus-historical-control EIA D/DF APE contrast between refitted (R) and original frozen historical matches (F). Units are percentage points (pp); figures rounded to six decimal places.

`F → H → R` is control replacement first, followed by occurrence coverage change; `F → J → R` is coverage change first, followed by control replacement. The symmetric estimates average the two orderings for the corresponding component.

| BA | Proxy | Total R−F | Forward replacement H−F | Forward coverage R−H | Reverse replacement R−J | Reverse coverage J−F | Symmetric replacement | Symmetric coverage |
|---|---|---:|---:|---:|---:|---:|---:|
| CISO | A | +0.491167 | +0.285098 | +0.206070 | +0.264793 | +0.226374 | +0.274945 | +0.216222 |
| CISO | B | +0.174674 | −0.104478 | +0.279152 | −0.144228 | +0.318902 | −0.124353 | +0.299027 |
| CISO | C | +0.162549 | −0.269276 | +0.431825 | −0.301526 | +0.464075 | −0.285401 | +0.447950 |
| AZPS | A | +0.112632 | +0.011438 | +0.101194 | −0.003629 | +0.116261 | +0.003904 | +0.108727 |
| AZPS | B | +0.084149 | −0.012759 | +0.096909 | −0.029155 | +0.113305 | −0.020957 | +0.105107 |
| AZPS | C | +0.055669 | −0.032194 | +0.087863 | −0.048703 | +0.104372 | −0.040449 | +0.096118 |
| BPAT | A | +0.015695 | +0.002435 | +0.013260 | −0.018583 | +0.034278 | −0.008074 | +0.023769 |
| BPAT | B | +0.120654 | +0.158592 | −0.037938 | +0.179763 | −0.059109 | +0.169178 | −0.048524 |
| BPAT | C | −0.042739 | −0.046262 | +0.003523 | −0.059174 | +0.016436 | −0.052718 | +0.009980 |

Rounded columns may differ by approximately 0.000001 pp from the exact sum. The per-replicate calculations were checked at `abs_tol=1e-10`.

## Same pseudo-event occurrence set: historical control substitution

The common-only comparison uses precisely the **intersection** of pseudo-event occurrence IDs matched under F and R, and only changes the historical control assignment. It does not incorporate newly matched or lost pseudo-events.

| BA | Proxy | Fixed historical-control mean on common occurrences (pp) | Refit historical-control mean on common occurrences (pp) | Same-occurrence substitution (pp) | Valid common draws |
|---|---|---:|---:|---:|---:|
| CISO | A | +1.266375 | +1.583365 | +0.316990 | 599 |
| CISO | B | +0.956278 | +0.807792 | −0.148486 | 599 |
| CISO | C | +0.378321 | −0.008546 | −0.386867 | 600 |
| AZPS | A | +0.012704 | +0.009075 | −0.003629 | 600 |
| AZPS | B | +0.009748 | −0.019407 | −0.029155 | 600 |
| AZPS | C | +0.000815 | −0.047888 | −0.048703 | 600 |
| BPAT | A | +0.049249 | +0.030666 | −0.018583 | 600 |
| BPAT | B | −0.440271 | −0.260508 | +0.179763 | 600 |
| BPAT | C | +0.562696 | +0.503521 | −0.059174 | 600 |

Note: the common-only measure is **not** generally equal to either additive replacement component, because it uses the intersection denominator. The values reproduce the actual paired 600-draw source audit.

## Coverage and original event clustering

Each BA contributes only **4–5 original independent event episodes**; 600 bootstrap replicates are not independent original extreme events. Candidate A/B/C geography remains unapproved, and original historical EIA D/DF first-issued timestamps remain unverified. Both matching algorithms are retrospective. Because the frozen comparator can reuse a historical control for duplicate pseudo-occurrences while refitted matching requires distinct controls in each draw, the symmetric accounting is **not** a causal attribution, bias correction, or validated inferential confidence interval.

The observed nonzero path dependence in replacement assignments demonstrates that a single decomposition-order choice can alter how much of total APE difference is *labeled* selection of controls versus change in coverage. The total R−F remains invariant.

## Reproducibility

- Code: `scripts/c2_e2_bootstrap_two_order_common_support.py`
- Workflow: `.github/workflows/c2-e2-bootstrap-two-order-common-support.yml`
- Regression tests: `tests/test_c2_e2_bootstrap_two_order_common_support.py`
- Source output: `bootstrap_two_order_common_set_summary.csv`, `bootstrap_two_order_replicate_audit.csv`, and `scientific_admission.json` in verified artifact `15538774663`
- [Successful real-source run](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46743943035)
- [Successful post-fix synthetic test run](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46743982518)

This completed analysis is a **methodological sensitivity exercise**. Neither forecast skill improvements, anthropogenic climate attribution, nor operational grid-weather exposure geography are established.
