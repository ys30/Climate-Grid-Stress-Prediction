# C2 E2 — Exact paired bootstrap matching decomposition: preregistered calculation

## Original data and design

This analysis **does not introduce any new observed data**. It replays the original
2024 frozen 51 BA-event-days / 14 episode identifiers, verified 2023 historical
controls, source-qualified genuine ERA5 candidate A/B/C, and 600 paired bootstrap
episode draws per BA/proxy (seed `20261201`). It must reproduce the original
600-draw pilot's nine valid-pair counts, numbers of duplicated original
event dates, counts of more/fewer matched pseudo-observations, and original
fixed/refitted average differences within numerical precision.

The reference matching scenario is adjacent month, same weekday, observed peak
difference no greater than 10%, and candidate daily-mean ERA5 temperature
difference no greater than 2°C.

## Exact ordered decomposition

Identify each bootstrap pseudo-event by **(episode draw occurrence index,
original event day)**, rather than by day alone: otherwise multiple draws of
the same original episode would be inadvertently collapsed.

Within each resampled draw:

- `F`: mean event-minus-control EIA D/DF APE over pseudo-event occurrences
  selected by the **original fixed** historical matches.
- `R`: analogous mean over occurrences selected by **fresh one-to-one**
  historical control matching, with unique 2023 control dates per draw.
- `H`: a bridge estimator using the exact **F selected pseudo-occurrences**.
  If an occurrence also has an **R** match, swap its original 2023 control to
  the corresponding R control; otherwise retain its original F control.

The identity is exactly `R - F = (H - F) + (R - H)`.

- `H - F` is **common-occurrence historical-control substitution** on the fixed
  matched denominator.
- `R - H` is the **coverage/composition/denominator residual**, including
  newly matched or unmatched pseudo-occurrences and their weighting effects.
- A separate common-only mean is also recorded where at least one occurrence
  matched in both; it is **not** the exact additive component because the
  common-only mean uses a different denominator.

**This is order-dependent accounting, not a unique decomposition or causal
mediation analysis.** Reversing the order of substitution and coverage changes
the individual terms. The R-versus-F algorithm also differs in treatment of
repeated control reuse within a bootstrap draw.

For every draw with matches under both algorithms, the code verifies the exact
identity to absolute numerical tolerance `1e-10`. For empty-match draws, no
zero is imputed; missing components are recorded and excluded from paired means.
The audit also records intersection, fixed-only, refit-only pseudo-occurrence
counts and changed 2023 controls on common observations.

## Scientific restrictions

Only 4–5 actual event episodes per BA, unapproved candidate BA geography,
unverified first-issued historic EIA DF timestamps and nonrandom matchability.
No hypothesis testing, calibrated confidence interval, climate causality,
future predictive performance, or PyPSA-ready spatial load attribution is
permitted. Do not interpret a decomposition component as bias removal.

Code: `scripts/c2_e2_bootstrap_matching_decomposition.py`.
Actual-source workflow:
`.github/workflows/c2-e2-bootstrap-matching-decomposition.yml`.
Synthetic invariants:
`tests/test_c2_e2_bootstrap_matching_decomposition.py`.
The analysis has been submitted; the real-source CI result must be checked
before any numeric findings are added to the paper.
