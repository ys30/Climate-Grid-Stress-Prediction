# C2 E2 — 600-draw original event cluster bootstrap rematching pilot: real results

## Evidence and current status

The first **real** source-locked paired event-cluster bootstrap pilot has **passed**:
[run 46730142171](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46730142171),
artifact `15532652766`, SHA-256 of archive
`06dfdc7e002fd98285471906ad2ae8ab0419d7d9d7329284e6ae06a43dad00ff`.
The independently created synthetic duplicate-occurrence tests passed:
[run 46730196047](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46730196047).

The original 51 event BA-days across 14 event episodes, the frozen
2023 historical control pool, and the original three genuine A/B/C
candidate ERA5 temperature sources were validated. A/B/C geography remains
**unapproved**, and first-issue-time D/DF provenance remains **unverified**.

**Protocol:** 600 draws of 4–5 original episode IDs per BA, sampled with
replacement. Every drawn episode includes all original constituent days.
The draw sequence is paired identically across masks A/B/C within BA.
Fixed-pair comparator reuses originally selected 2023 controls for repeated
pseudo-event dates; the refitted comparator assigns distinct historical
2023 controls within each draw.

## Actual pilot results (source-log values)

Values below are the mean of valid draw-level retrospective **event minus
historical-control EIA D/DF APE contrasts**, in percentage points (pp).
The paired mean difference is `refit minus fixed` within valid paired draws.

| BA | Proxy | Original matched event BA-days | Fixed bootstrap mean (pp) | Refit bootstrap mean (pp) | Paired refit−fixed mean (pp) | Valid paired draws |
|---|---|---:|---:|---:|---:|---:|
| CISO | A | 5/17 | +1.546 | +2.037 | +0.491 | 599/600 |
| CISO | B | 6/17 | +1.086 | +1.261 | +0.175 | 599/600 |
| CISO | C | 6/17 | +0.434 | +0.597 | +0.163 | 600/600 |
| AZPS | A | 16/16 | −0.104 | +0.009 | +0.113 | 600/600 |
| AZPS | B | 16/16 | −0.104 | −0.019 | +0.084 | 600/600 |
| AZPS | C | 16/16 | −0.104 | −0.048 | +0.056 | 600/600 |
| BPAT | A | 9/18 | +0.015 | +0.031 | +0.016 | 600/600 |
| BPAT | B | 10/18 | −0.381 | −0.261 | +0.121 | 600/600 |
| BPAT | C | 11/18 | +0.546 | +0.504 | −0.043 | 600/600 |

### Diagnostics: duplicated original event-day occurrences

| BA | Proxy | Draws with duplicated original event dates | Draws with more rematched event occurrences | Draws with fewer rematched occurrences |
|---|---|---:|---:|---:|
| CISO | A | 577/600 | 122/600 | 300/600 |
| CISO | B | 577/600 | 93/600 | 316/600 |
| CISO | C | 577/600 | 123/600 | 353/600 |
| AZPS | A/B/C | 578/600 each | 0/600 each | 393/600 each |
| BPAT | A | 545/600 | 0/600 | 455/600 |
| BPAT | B | 545/600 | 0/600 | 455/600 |
| BPAT | C | 545/600 | 0/600 | 545/600 |

CISO A and B each have **one** zero-match paired draw, explicitly excluded
from reported numerical means (599 valid draws). All other rows have 600.

**Important:** duplicated original dates are pseudo-observations generated
by bootstrap resampling. They **do not increase the number of independent
original events**. More/fewer match comparisons are relative to frozen-pair
bootstrap *occurrences*, not independent original event BA-days. The
difference in matched denominators is part of the observed method difference.

## Empirical pilot percentile endpoints (NOT confidence intervals)

These are **2.5th–97.5th descriptive percentiles** of the *paired*
`refit−fixed` draw-level contrasts, not formal CIs, significance tests, or
calibrated uncertainty coverage:

| BA | A (pp) | B (pp) | C (pp) |
|---|---|---|---|
| CISO | [−1.504, +3.329] | [−2.402, +3.065] | [−2.500, +2.339] |
| AZPS | [−0.412, +0.751] | [−0.436, +0.751] | [−0.607, +0.751] |
| BPAT | [−0.551, +1.087] | [−0.653, +1.145] | [−0.393, +0.393] |

Every interval of empirical paired differences includes zero. This does
not constitute a formal null-hypothesis test.

## Scientific interpretation and remaining work

- Reoptimization changes both the historical control assignments and the
  maximum number of matchable pseudo-event occurrences because it enforces
  one unique 2023 control per resampled draw, unlike the frozen-pair comparator.
- The *matched-only* estimand therefore varies by algorithm; a paired mean
  contrast does **not isolate** the pure effect of control reassignment.
- The original one-to-one matching objective minimizes peak gap plus a
  smaller temperature discrepancy and index tie breaks. It does **not**
  optimize prediction APE directly, but conditioning on successful matching
  can still create selection bias.
- Tiny episode counts (only 4–5 per BA), nonrandom matchability, unapproved
  geographic proxies and unverifiable initial D/DF issuance vintages prevent
  causal attribution, prospective-skill claims and formal inferential
  confidence statements.
- Further analysis should hold a **common matched pseudo-event occurrence
  set fixed** when comparing original and refitted controls, explicitly
  separate assignment substitution from new/lost matches, and test a
  frequency-weighted control-reuse-aligned alternative before attempting
  calibrated episode-level bootstrap inference.

## Reproducible source paths

- `scripts/c2_e2_episode_bootstrap_rematching_pilot.py`
- `.github/workflows/c2-e2-episode-bootstrap-rematching-pilot.yml`
- `tests/test_c2_e2_episode_bootstrap_rematching_pilot.py`
- `reports/C2_E2_EPISODE_BOOTSTRAP_REMATCHING_PILOT_PROTOCOL.md`

**Not approved:** model training, climate-change causality, operational
forecast performance or validated BA spatial exposure.
