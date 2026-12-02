# E2 publication figure package — provenance and handoff (2026-12-02)

## Verified current status

The manuscript [source-locked figure generation workflow #46958136664](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46958136664) **passed**, including its schema and source accounting tests. The prior failure in #46774197136 was caused by reading the nine-column decomposition table as eight columns; this was repaired in commit `7421fb08`. The current workflow also includes [verified source-table tests](../tests/test_c2_e2_manuscript_figures.py) added in `9320d0f2` and wired in `4d1e9b41`.

**Exact archive**: GitHub Actions artifact ID `15646789275`, named `c2-e2-SOURCE-LOCKED-MANUSCRIPT-FIGURES-PNG-PDF-SVG`, size 203,411 bytes, archive SHA256 `25370e30bf4f7fe6cbcffa1c48e778283353bfa79875b417f09c6c06b01eb9dd`.

[Obtain eight-file archive](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46958136664/artifacts/15646789275).

## Exact contents

| File | Interpretation |
|---|---|
| `figure_2_matchability.png` / `.pdf` / `.svg` | Primary BA/proxy source-matched event coverage, with matched and total event counts |
| `figure_3_two_order_components.png` / `.pdf` / `.svg` | Symmetric descriptive control-substitution and matched-coverage components |
| `figure_coverage_data.csv` | Versioned plotting data extracted from frozen primary reference Table 1 |
| `figure_decomposition_data.csv` | Versioned symmetric decomposition plotting data verified against the nine-scenario summary |

The figure data are derived from existing source-verified Markdown tables under `reports/`. No manual replacement of numeric results or artificial evidence was used.

## Reproduce locally

From a clean checkout, install Python 3.11, matplotlib 3.8+ and numpy 1.26+; then run:

```bash
python -m unittest discover -s tests -p 'test_c2_e2_manuscript_figures.py' -v
python -m scripts.c2_e2_manuscript_figures --out results/manuscript_figures
```

No original private weather source archives are needed **for rendering these two descriptive figures** because their numerators and decomposition estimates were already verified in the source-locked analyses. Reproducing the underlying ERA5/EIA computations still requires original controlled source artifacts and runs.

## Captions and status

Figure captions are incorporated in `manuscript/C2_E2_Retrospective_Extreme_Heat_Matching_Manuscript_DRAFT.md`. The figures are **generated and CI-verified**, not yet independently visually approved for journal specifications (font legibility, color accessibility, and vector panel dimensions should still be reviewed).

**Outstanding before a submission package:** real source BA geometry validation; EIA D/DF issuance vintage; completed referenced literature review; journal-specific declarations, title and author block; and transfer of the artifact to persistent archival storage. GitHub Actions outputs have time-limited retention.

This is a retrospective descriptive matching study, **not** climate attribution, demonstrated forecast improvement, or operationally verified first-issued forecast-skill evaluation.
