# C2 E3 — Paired extreme-load prediction error evaluation (2026-12-05)

**Status:** executable analysis and synthetic contract tests added; **no new authentic model scores are claimed**.

## Inputs and outputs

`python -m scripts.c2_e3_paired_peak_evaluation <input.csv> --reference-model calendar --challenger-model weather --output results/e3_paired_peak.json`

The input table requires `ba,date,year_block,model,regime,actual_peak_mw,predicted_peak_mw,episode_id`. One row per BA–date–model–regime; only exact paired dates are compared. Every target must be positive, every forecast nonnegative, and the source year must match the predeclared development/previously-inspected blocks.

- `calendar_only` = seasonal/calendar-only comparator.
- `hindsight_oracle` = realized ERA5 exposure, NOT weather available to an operator at issue time.
- `issue_time_candidate` = a putative issued-weather input, to be admitted independently by `c2_e3_feature_availability_gate.py` and source/issuance verification.

The evaluation reports model-specific paired MAE, signed bias (prediction minus observed), share of underforecast days, mean magnitude conditional on underforecast, and paired model differences. The negative sign of `paired_delta_mae_mw` indicates improvement on the **same paired days**, not operational forecasting readiness.

**Scientific safeguards:** model-labelled 2024–25 comparisons are already inspected, not blind tests; an observed high-load subset cannot be equated with actionable alert recall. Unmatched dates are excluded from both arms but must be reported in a future full denominator waterfall. An `episode_id` is counted by year/episode combination, not by number of correlated event days. Bootstrap intervals are intentionally NOT generated, even if the independent episode count reaches 8; this requires a separately validated cluster resampling implementation.

## Next execution admission

1. Reuse the authentic source-verified evaluation artifacts only after checking actual target definitions, full BA/date coverage, model forecast timestamps and geometry; the present evaluator does not certify data authenticity.
2. Run `calendar-only Ridge` versus `observed-ERA5 Ridge` and similarly paired Huber comparisons, never mix estimators when claiming weather-feature marginal value.
3. Report paired samples, excluded observations, signed high-load errors and event-duration strata (2–3, 4–7, >=8 consecutive days) in a distinct empirical extension.
4. Keep AZPS 2023 out of any newly claimed source-admitted full-year analysis until its original negative demand QA is resolved without silent deletion.
5. Demand new independent issue-time weather forecasts and a genuinely uninspected period before prospective forecast claims.

See [E3 admission protocol](C2_E2_E3_EXTREME_FORECAST_ADMISSION_PROTOCOL_2026_11_26.md), [E2 to E3 handoff](C2_2026_12_05_E2_SOURCE_GATE_AND_E3_PYPSA_HANDOFF.md).
