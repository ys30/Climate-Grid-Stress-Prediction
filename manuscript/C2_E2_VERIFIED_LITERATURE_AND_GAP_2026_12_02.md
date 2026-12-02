# C2 E2 — Verified literature foundations and defensible research gap
**Search/review date:** 2026-12-02. **Status:** targeted source-verified initial review; not a claim of exhaustive systematic literature review.

## 1. Verified primary sources (with journal metadata)

**[R1] U.S. Energy Information Administration (EIA).** "About the Hourly Electric Grid Monitor / Form EIA-930" (official documentation). https://www.eia.gov/electricity/930-content/about.html

- Defines the hourly demand and BA-level day-ahead demand forecast records.
- States BA-provided day-ahead forecasts for the next day, with a typical publication schedule for forecasts of today's hours.
- Data are in BA reporting time zones and follow the *hour-ending* convention; DST can result in 23- and 25-hour days.
- Warns that raw BA data may be revised, that some series are collected multiple times at different lags, and that some aggregated data undergo anomaly handling. **Crucial:** current API data do not by themselves authenticate original first-published forecast snapshots.
- E2 action: cross-check BA local-hour conversions and calendar-date aggregation; distinguish latest historical `DF` values from auditable issue-time snapshots.

**[R2] Hersbach, H., et al. (2020).** The ERA5 global reanalysis. *Quarterly Journal of the Royal Meteorological Society*, **146**(730), 1999–2049. DOI: https://doi.org/10.1002/qj.3803

- Establishes ERA5 as a global atmospheric reanalysis.
- Does **not** establish that an arbitrary sampling mask matches a power balancing-authority service footprint. BA geography validation remains project-specific.
- E2 action: source-defined A/B/C masks are *candidate exposure proxies* only. Archive exact geometries and area weights; add uncertainty/crosswalk validation before claiming operational coverage.

**[R3] Austin, P. C. (2011).** An introduction to propensity score methods for reducing the effects of confounding in observational studies. *Multivariate Behavioral Research*, **46**(3), 399–424. DOI: https://doi.org/10.1080/00273171.2011.568786

- Provides general observational matching context and design cautions.
- E2 does **not** implement propensity score matching or a propensity-score causal estimator. Do not describe the current constrained assignment as such.

**[R4] Abadie, A., & Imbens, G. W. (2008).** On the failure of the bootstrap for matching estimators. *Econometrica*, **76**(6), 1537–1557. DOI: https://doi.org/10.3982/ECTA6474

- Shows the standard nonparametric bootstrap can fail to give valid inference for certain matching estimators. This result does **not automatically prove** that E2's custom episode-resampling algorithm is invalid; it establishes that validity cannot be assumed from resampling alone.
- E2 action: keep all 600-draw distributions labeled *pilot descriptive sensitivity*, not calibrated confidence intervals or hypothesis tests. With 4–5 original episodes/BA, independent-event information is especially thin.

**[R5] "Electricity load forecasting under extreme heat and cold waves" (2026).** *Nature Communications*, **17**, article **10041**, published **2026-08-21**. DOI: https://doi.org/10.1038/s41467-026-77014-0

- Recent directly relevant 2026 study develops and evaluates extreme-event load forecasting using synthesized/disentangled weather-related examples and real-world load datasets.
- Distinguishes E2's methodological contribution from a state-of-the-art *new forecasting model*. E2 only evaluates **retrospective archived BA forecast-record APE contrasts**, matching coverage and historical-control sensitivity; E2 does **not** show prospective skill gains or benchmark forecasting algorithms.
- Authors and any quantitative improvement percentages require a dedicated original bibliographic check before author-year citation in the manuscript. No unsupported names or performance percentages are inserted here.

## 2. Research gap framing (bounded, not a priority claim)

Recent research directly targets improving load forecasts under weather extremes [R5], and EIA already provides accessible historical actual load and day-ahead forecast records [R1]. A distinct, narrower issue is whether **retrospective matched-event comparisons** are robust to limited support, clustered original events, constrained control assignment, and imperfect BA-weather spatial proxies.

**Proposed contribution, conditional on further review:**

1. Transparently report **original-to-matched event BA-day retention** per BA and spatial proxy, rather than presenting a matched-only APE statistic without the original denominator.
2. Diagnose the difference between **fixed-pair episode deletion** and **reoptimized historical control assignment** (252 correlated LOO checks; not independent replications).
3. Isolate numerical changes due to controls substituted on a common pseudo-event occurrence set versus **changes in matchability / selected sample composition**, using order-reversed descriptive accounting for transparency.
4. Reconstruct data provenance and disclose unapproved BA masks, hour-ending/UTC versus BA-local timestamps, and unresolved **first-issued `DF` forecast vintage**.

**What not to claim:** first paper on extreme-weather grid forecasting, new physics of heat–load interaction, causal climate-driven forecast degradation, improved operational prediction, statistically significant BA effects, or validated EIA forecast issue times.

## 3. Methods and data implications for E2

- The **EIA-930 metadata issue is material**: documentation distinguishes BA-local hour-ending timestamps, reported hourly observations and revised historical data. Source archival access and correct time alignment matter to interpreting `APE`.
- The **matching bootstrap issue is material**: traditional matching-inference guarantees do not transfer automatically to E2's repeated episode pseudo-events, one-to-one 2023 controls and different historical control reuse rules. Keep it an empirical perturbation distribution.
- ERA5 is credible **as a reanalysis**, not proof that candidate BA masks A/B/C spatially represent the operational footprints.
- The 2026 extreme-load forecasting paper should be treated as **adjacent context**, not framed as a direct reproduction benchmark: its predictive task and E2's retrospective archive-comparison task are different.

## 4. Explicit publication blockers

1. Validate the 2024 extreme-event definition and reproduce original event list with date/hour/BA.
2. Resolve the BA-local hour ending versus UTC day allocation including DST and weather aggregation.
3. Acquire or otherwise authenticate *as-issued* historical D/DF forecasts; if impossible, consistently name the outcome **historical archive-record APE**, not real-time operational forecast error.
4. Validate actual BA spatial geographies and temperature weights; do not describe candidate ERA5 masks as certified coverage.
5. Broaden the review to targeted grid-weather validation papers and clustering/matching inference specific to time series before a novelty claim.
6. Establish authors/affiliations/funding/ethics/COI/AI declarations and target journal format.

## 5. Search and quality note

All five entries above have source pages or DOI metadata checked directly. R1 official EIA; R2 journal/DOI; R3 PubMed/journal; R4 journal/DOI; R5 Nature Communications/PubMed/DOI. This is a focused curated source base only, not systematic bibliometric coverage. Some surrounding research methods, such as propensity-score causal identification, are **not applied** by this project and are included for methodological framing rather than to imply implementation.

**Source links:** [EIA-930](https://www.eia.gov/electricity/930-content/about.html); [ERA5](https://doi.org/10.1002/qj.3803); [Austin](https://doi.org/10.1080/00273171.2011.568786); [Abadie–Imbens](https://doi.org/10.3982/ECTA6474); [Nature Communications 2026](https://doi.org/10.1038/s41467-026-77014-0).
