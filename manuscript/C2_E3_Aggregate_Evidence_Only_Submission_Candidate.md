# C2 E3 — Aggregate-supported manuscript candidate (separate from full working draft)

# Average retrospective load-prediction gains and conditional extremes: a source-audited comparison across four Western U.S. balancing authorities

**Version:** 2026-12-07. **Status:** Evidence-limited manuscript candidate / not certified ready to submit. No absent prediction records are claimed recovered. This is a narrower source-auditable alternative to `C2_E3_Extreme_Load_Reliability_Realized_Weather_Retrospective_DRAFT.md`.

## Abstract

**Background.** Improved average error in electricity-load prediction does not determine performance on retrospectively selected extreme-demand episodes. **Methods.** We audit three repository-committed summary CSVs from previously run calendar-only and calendar-plus-realized-ERA5 retrospective daily-load experiments in four Western U.S. balancing authorities (AZPS, BPAT, CISO and SRP). Model fitting used earlier years, followed by the held-out calendar years 2023–2025, which have since been inspected. We compare year-averaged held-year MAE and, separately, source-reported day-weighted persistent-event MAE differences. **Results.** The archived annual summary shows lower mean MAE with realized weather in 11/12 BA×target groups and reports 33/36 weather-winning annual comparisons. For SRP daily peak demand, the original-training Ridge weather-minus-calendar year-mean MAE is +15.178 MW, versus −83.403 MW for the corresponding Huber comparison. In a separate, observed-outcome-selected persistent high-load cohort (142 days; 19 source-defined episode segments), the source-reported contrasts are +156.420 and −290.978 MW. Ridge's annual SRP peak difference changes sign to −85.054 MW under a separately fitted training-only exclusion of source-flagged observations. **Conclusions.** These aggregate observations identify descriptive sensitivity to estimator choice, training-source rules and scoring cohort. They do not establish prospective forecasting skill, causal effects, statistical independence of episode segments, signed per-day underforecast frequency or physical grid reliability. Original date-level prediction ZIPs are not available for independent reanalysis, and test-period ERA5 is realized weather rather than an issue-time forecast.

**Keywords:** electricity-load forecasting; retrospective assessment; extreme demand; robust regression; realized ERA5; reproducibility; balancing authorities.

## 1. Introduction

Forecast accuracy is not one-dimensional. MAE is an interpretable summary of average absolute residuals, but does not reveal whether a model's largest errors cluster in high-demand conditions, whether the residual signs are balanced, or whether an intervention that changes training observations changes the model comparison. Forecast evaluation and probabilistic prediction literatures have long emphasized careful definition of scoring rules, denominators and forecasting information (Hyndman and Koehler, 2006; Gneiting and Raftery, 2007; Hong and Fan, 2016).

The original C2 historical experiments used demand from four U.S. balancing authorities (BAs) and candidate-area ERA5 reanalysis. ERA5 reconstructs historical atmospheric conditions (Hersbach et al., 2020); it is *not* a weather forecast vintage available at the demand forecast's issuance time. The comparison therefore answers a narrow hindsight question: **how did realized-weather explanatory information correlate with errors in these previously fitted daily-load models?** It does not answer whether an operator would have known the weather conditions or forecasted an extreme-demand event correctly in advance.

Our contribution is a **source-audited descriptive contrast** between (i) broad BA×target year-average improvements, (ii) differently selected persistent-event MAE patterns in SRP, and (iii) sensitivity to a training-only data-source flag rule. We separate findings verified as arithmetic and denominator consistency in three committed summaries from earlier unreplicated day-level reports. We do not use the present data to assert a statistically significant estimator ranking.

## 2. Materials and methods

### 2.1 Scope and historical design

The previous load archive described 210,432 BA×UTC hourly observations and 8,732 complete BA×UTC days; these original hourly records are not independently reprocessed in this narrower audit. The historical evaluation used AZPS, BPAT, CISO and SRP, daily maximum hourly demand (peak), within-day hourly 95th percentile (P95), and daily mean, with chronological training through 2022/2023/2024 for held-year evaluations in 2023/2024/2025. The annual source table contains 12 BA×target aggregates (4×3), each based on three chronological held-year summary scores.

Calendar versus realized-weather comparisons were made within the same named estimator. Original-training Ridge and Huber summaries and a separate training-only source-flag exclusion sensitivity appear in an eight-model-by-two-training-variant source table (16 records). Each comparison's source table describes year-averaged MAE and counts 0–3 weather-winning test years. We do not have the individual date-level predictions or complete fitting records to reconstruct all coefficients, hyperparameters, original training membership or issued-weather availability.

The previously defined SRP persistent events were at least two consecutive complete UTC dates in the same held-out year and event category. The source-only persistent table provides three separately defined SRP-peak cohorts: cold tail, warm tail and **observed** high load. Categories may overlap in physical dates; the source episode counts are counts of original episode *segments*, not independently validated weather systems.

### 2.2 Estimands

For a held-year test `t`, define `MAE_C,t` for calendar-only predictions and `MAE_W,t` for the calendar-plus-realized-weather predictions of a fixed estimator. The annual statistic is the **unweighted mean over three held years**:

```text
Annual ΔMAE = (1/3) × Σ_t (MAE_W,t − MAE_C,t),  t ∈ {2023,2024,2025}.
```

The persistent-event source statistic is a **day-weighted conditional** difference, estimated within each source-defined retrospective event cohort `G`:

```text
Event ΔMAE_G = [Σ_(i in G) |ŷ_W,i − y_i| − Σ_(i in G) |ŷ_C,i − y_i|] / |G|.
```

Negative values indicate lower MAE after realized-weather augmentation, **within a specified estimator and cohort**. A pooled event-day statistic and an annual mean of three held-year statistics do not generally share weights or dates. Differences across estimators here are descriptive and have not been independently rematched by original individual prediction day. Signed residuals and conditional underforecast frequency require original day-level rows; neither can be deduced from aggregate MAE.

### 2.3 Auditing and statistical limits

This manuscript audits three real repository CSVs and their frozen-source summary fields:

1. `results/source_only/C2_FOUR_BA_2023_2025_RETROSPECTIVE_EXPANDING_YEAR_WEATHER_VS_CALENDAR_MAE_SUMMARY.csv` (12 records).
2. `results/source_only/C2_2026_11_26_HUBER_VS_RIDGE_SOURCE_IMMUTABLE_DAILY_PEAK_RETROSPECTIVE.csv` (16 records).
3. `results/source_only/C2_2026_11_26_SRP_PERSISTENT_PEAK_HUBER_RIDGE.csv` (six records).

The committed `scripts/c2_e3_existing_retrospective_aggregate_audit.py` verifies record keys, weather-versus-calendar MAE identities, source-only negative findings, three-year win counts, reported SRP event denominators and cross-table Ridge agreement allowing rounding. The companion `scripts/c2_e3_manuscript_source_consistency.py` checks published full-draft table cells against these same CSVs. These tests cannot establish record-level original-source authenticity, model reproducibility or interval coverage.

The original SRP source table contains exploratory week-block percentile endpoints, but this alternative manuscript **does not report them as confidence intervals**. Serially dependent days, spatial correlation, overlapping outcome-selected categories and already-inspected model evaluation preclude claims of independently calibrated inference. No new statistical significance test is carried out here.

## 3. Results

### 3.1 Annual year-average Ridge peak comparison

**Table 1.** Ridge daily peak weather-versus-calendar MAE across the three inspected held-out years. Each entry is the arithmetic mean of three held-year MAEs (MW); Δ = weather minus calendar; negative favors realized-weather augmented regression. All numbers are rounded from the source record.

| BA | Calendar peak MAE (MW) | Realized-weather peak MAE (MW) | ΔMAE (MW) |
|---|---:|---:|---:|
| AZPS | 612.7 | 500.8 | −111.9 |
| BPAT | 519.2 | 473.7 | −45.4 |
| CISO | 1985.8 | 1867.9 | −117.9 |
| SRP | 1304.8 | 1320.0 | **+15.2** |

Across all three targets and four BAs, 11 of the 12 original annual groups have negative year-average ΔMAE; SRP peak is the sole positive exception. The source-reported weather-winning held-year comparisons sum to 33/36. These are distinct counts and cannot replace individual 36-fold original performance records.

### 3.2 SRP conditional persistent-event cohort contrasts

**Table 2.** Within-estimator SRP daily peak conditional error contrasts on different retrospectively identified persistent-event populations. Event days may overlap between categories; source-reported episode segments are not established as independent events. Values are source-committed day-weighted ΔMAE (MW).

| SRP persistent category | Source event days | Source episode segments | Ridge ΔMAE (MW) | Huber ΔMAE (MW) |
|---|---:|---:|---:|---:|
| Cold | 95 | 31 | −266.066 | −206.447 |
| Warm | 130 | 33 | **+294.857** | −266.567 |
| Observed high load | 142 | 19 | **+156.420** | −290.978 |

Unlike the annual peak averages, these event statistics condition on previously selected extreme weather or on realized high load; they are not ex ante detection or alert-performance estimates. The warm and observed-high-load rows differ in sign across Ridge and Huber, but these comparisons do not demonstrate that changing estimator **caused** a gain, nor that Huber is superior on an untouched future cohort. We deliberately **do not treat the previously reported 142/142 Huber underforecast fraction as newly verified**: signed per-date residuals are not available in the three committed source summaries.

### 3.3 Sensitivity to original training-source flags

**Table 3.** SRP daily peak year-average MAE under two separately fitted training-sample rules. Original and exclusion variants must not be interpreted as matched causal interventions; exclusion is described as *training-only*, with exact held-out day membership awaiting independent source reconciliation.

| Estimator | Training rule | Calendar MAE (MW) | Realized-weather MAE (MW) | ΔMAE (MW) | Weather wins / 3 years |
|---|---|---:|---:|---:|---:|
| Ridge | Original | 1304.840 | 1320.019 | **+15.178** | 1 |
| Ridge | Exclude source-flagged training | 842.520 | 757.466 | **−85.054** | 3 |
| Huber | Original | 819.703 | 736.300 | −83.403 | 3 |
| Huber | Exclude source-flagged training | 825.286 | 740.463 | −84.823 | 3 |

For Ridge, both calendar and weather MAEs changed markedly after the training-only exclusion. The difference between changes in weather and calendar MAEs is −100.233 MW, which algebraically accounts for the contrast sign reversal; this value is **not the full weather-model error decrease** and is not a causal estimate of anomaly removal. The Huber contrast shifted by only approximately −1.420 MW under this same named sensitivity. These sensitivity results caution against interpreting the original Ridge exception as a stable, universal response to weather covariates.

## 4. Discussion

Taken together, the three verified aggregate summaries support a modest but testable proposition: **a historical mean-MAE benefit from adding realized weather can coexist with conditional extreme-cohort error worsening for an estimator**. The most compelling example is SRP, where Ridge's original annual peak ΔMAE is slightly positive and its persistent warm/high-load ΔMAEs are more strongly positive, while Huber's corresponding source-reported within-estimator differences are negative. However, aggregate signs alone cannot identify changes in error direction, risk of exceeding an operational limit, prediction calibration, or uncertainty about effect-size differences. Our analysis reports distinct descriptive estimands, not a formal model-comparison significance result.

There are four particularly consequential limitations. **First**, test-period ERA5 is reanalysis with hindsight access; an issued-weather forecast-vintage experiment could produce different results. **Second**, weather geographic masks remain unapproved for historical BA operational areas, and source anomalies—including negative AZPS demand values—have not been fully resolved for the E3 modeling sample. **Third**, the 2023–2025 results and event subsets have already been inspected, so a new blind sample is needed before selecting models or error thresholds using them. **Fourth**, the full daily prediction ZIPs are missing from the accessible repository, so neither the 52,392 earlier model-level prediction-row count nor the 7,626 within-estimator event-day paired-row ledger can presently be authenticated and reprocessed from original data.

The immediate reproducibility requirement is to restore one of the historically SHA-pinned original archives and reconcile the row-level within-estimator, date-level and episode denominators. A future operational extension would predefine forecast issuance times, published weather forecast vintage availability, independent BA geographic masks, a new untouched test split and explicitly asymmetric tail-risk metrics. A separate power-system simulation would then require source-qualified grid and demand inputs. The present demand-audit study must not be presented as a PyPSA or climate-attribution result.

## 5. Conclusions

Existing, cross-checked retrospective source summaries show that realized-weather augmentation reduced average MAE in most BA×target year-average groups, but that observed-extreme conditional MAE patterns depended on the fitted estimator and the original training-source rule. In SRP peak demand the Ridge weather comparison was positive in the original training summary, while Huber's was negative; a separately fitted source-flagged-training exclusion reversed the Ridge contrast. The defensible contribution is an **aggregate-level diagnostic of model, cohort and source-rule sensitivity**, not a verified day-level signed-bias or prospective reliability finding.

**Submission status:** This candidate presents a transparent, independently checkable **aggregate audit of previously executed experiments**. It is **not ready to assert complete original-study replication** until the date-level frozen archive and mapping are restored, and it should not be submitted as a validated operational load-forecasting or physical-grid-reliability study.

## Data availability and reproducibility

The three referenced original summary CSVs, their aggregate consistency audit and the extensive prior manuscript and supplementary methods are in `ys30/Climate-Grid-Stress-Prediction`. The complete original model prediction ZIPs, despite previously recorded SHA-256 values and recovery instructions, are **not accessible for independent reanalysis at this time**. The source CSVs summarize a previous execution and do not certify the original raw demand records, weather joins, model artifacts or the previously reported conditional signed-error rate. Links and source hierarchy: `manuscript/C2_E3_Submission_Readiness_and_Claim_Traceability.md` and `manuscript/C2_E3_Supplementary_Methods_and_Provenance_DRAFT.md`.

## References

1. Hong, T., & Fan, S. (2016). Probabilistic electric load forecasting: A tutorial review. *International Journal of Forecasting*, 32(3). https://doi.org/10.1016/j.ijforecast.2015.11.011.
2. Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. *International Journal of Forecasting*, 22(4), 679–688. https://doi.org/10.1016/j.ijforecast.2006.03.001.
3. Hersbach, H., et al. (2020). The ERA5 global reanalysis. *Quarterly Journal of the Royal Meteorological Society*. https://doi.org/10.1002/qj.3803.
4. Gneiting, T., & Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. *Journal of the American Statistical Association*, 102(477), 359–378. https://doi.org/10.1198/016214506000001437.

*Reference metadata, journal formatting and complete citations must be finalized against primary records before external submission. No author, funding or institutional declarations are inferred in this candidate.*
