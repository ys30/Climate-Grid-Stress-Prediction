# C2 E2 — Episode bootstrap with one-to-one rematching (pilot protocol)

## Scope and immutable sources

This is a **retrospective descriptive pilot**, not a validated causal or
forecast-skill experiment. Source event dates (2024), historical controls
(2023), and three unapproved candidate A/B/C ERA5 temperature sources are
identical to the previous full-cohort matching and episode-LOO analyses.
Original 51 BA-event-days, 14 independent original episode labels, and each
of the nine reference-scenario original event-to-control assignments are
strictly replayed before any bootstrap calculation.

The pilot fixes the **adjacent-month, ±2°C, same-weekday, within-10%-peak**
matching rule and repeats the same BA-specific episode resampling for
each spatial candidate A/B/C. No new real events or weather data are inserted.

## Paired algorithms per bootstrap draw

Each BA has its original set of four or five episode IDs. A draw samples
exactly that many episode IDs **with replacement**. For each appearance
of an episode in a draw, all its original days are included as separate
pseudo-event occurrences. Repeated dates count as duplicate pseudo-observations,
**not new observed dates**.

1. **Frozen-pair comparator:** for each pseudo-event occurrence, use its
   original full-cohort 2023 control if one existed. The same control can
   appear multiple times when an episode is repeatedly sampled.
2. **Reoptimization comparator:** solve the original one-to-one control
   matching problem on the full pseudo-event multiset. Each assignment
   consumes a distinct eligible original 2023 control date *within that draw*.

The two comparators therefore differ in **both assignment optimization and
control-reuse constraints**; the paired contrast does not identify a pure
causal impact of rematching. Their matched-event denominators may differ,
and the mean APE contrast is conditional on matching success. Each BA uses
the same seeded episode draw sequence under all three geography candidates.

The pilot plans **600 episode draws per BA/proxy (5,400 draw × proxy
evaluations)**. It archives the complete replicate audit, including
duplicate-occurrence counts and both matched-event denominators. Quantile
ranges are **uncalibrated descriptive empirical percentiles**, not formal
95% confidence intervals or p-values. Empty matched draws are explicitly
counted, not silently treated as zero APE difference.

## Explicit scientific gates

The original A/B/C candidate geometries have **not** been accepted as
actual BA service areas. The first-issued historical EIA D/DF forecast
vintage is **unverified**. Replicate recalculation does not account for
uncertainty in event definition, temperature exposure polygons, control
pool selection, or the outcome measurement provenance. Do not claim model
training admission, prospective skill, climate change causation, or
statistical significance.

## Executable source and CI

- Main code: `scripts/c2_e2_episode_bootstrap_rematching_pilot.py`
- Real-source workflow: `.github/workflows/c2-e2-episode-bootstrap-rematching-pilot.yml`
- Synthetic negative contracts:
  `tests/test_c2_e2_episode_bootstrap_rematching_pilot.py`
- Contract CI:
  `.github/workflows/c2-e2-episode-bootstrap-rematching-tests.yml`
- Original source-locked reoptimized LOO:
  [run 46720511767](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46720511767)

This protocol describes submitted code, and does **not** attest that the
new 600-draw real-source run has completed successfully.
