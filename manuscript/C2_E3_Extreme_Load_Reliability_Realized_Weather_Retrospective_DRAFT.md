# C2 E3 manuscript working draft

# When better average load prediction does not ensure reliable extreme-load performance: retrospective evidence from four Western U.S. balancing authorities

**Status as of 2026-12-07:** SOURCE-SUPPORTED RETROSPECTIVE WORKING DRAFT; **not** a new blind model evaluation, operational forecast, validated climate-change attribution, or future PyPSA result.

## Abstract (provisional, evidence-limited)

Weather-sensitive models can lower average electricity-load prediction error without necessarily improving reliability in high-demand events. We examine previously completed, chronological held-year retrospective evaluations of daily demand targets in four Western U.S. balancing authorities (AZPS, BPAT, CISO, and SRP) over 2023–2025. All models were fitted on earlier years; test-year weather inputs were *realized candidate-area ERA5 reanalysis*, not weather forecasts available at issuance time. The previously published reports describe 72 held-year model scores, 36 paired weather-versus-calendar fold/target comparisons, 52,392 model-level daily prediction rows from Ridge/Huber evaluations, and 7,626 within-estimator event-day pairs. The two full prediction archives are currently unavailable for independent reinspection; only their deposited aggregate CSV excerpts can be cross-checked in this repository. Reconciliation of GitHub-committed summary CSVs confirms lower mean weather-model MAE for 11 of 12 BA×target annual aggregate groups. SRP is an important exception: for daily peak demand, Ridge weather augmentation increased average MAE by 15.178 MW whereas Huber weather augmentation reduced it by 83.403 MW. In the separate, retrospectively selected 142-day/19-episode SRP persistent observed-high-demand cohort, the corresponding changes were +156.420 MW and −290.978 MW. An earlier date-level report states that Huber underpredicted all 142 selected observed-high-load event days, but this signed-error fraction cannot be recalculated from the available aggregate tables. This difference between overall accuracy, conditional tail scoring and forecast bias warrants an explicit extreme-load reliability analysis. Unverified BA weather geography, anomalous original demand records, the nonblind evaluation history and the absence of issued weather forecasts prohibit operational or causal claims.

## Evidence availability and verification tiers

| Evidence tier | Accessible source | What is verifiable now | What remains unverified |
|---|---|---|---|
| **A — committed historical aggregate observations** | Three immutable, source-labelled CSVs under `results/source_only/` | 12 BA×target annual averages, 16 peak model-training summary rows, six SRP persistent peak strata, within-table identities and source sensitivity | Daily residuals, yearly absolute errors and statistical independence |
| **B — earlier locally executed date-level results, documented in reports** | November 26 audit reports and frozen ZIP hashes | Previously reported model/event record totals, 210 groups, SRP high-load conditional 142-day underforecast statement as **historical report only** | Independent reproduction of the individual daily rows or that 100% conditional underforecast fraction |
| **C — executable verification contracts** | Frozen ZIP intake, source-byte export/reverification, normalized event-day analysis and synthetic CI tests | Software correctness on synthetic test fixtures and source summary arithmetic | Authenticity of missing ZIPs, original-to-normalized row mapping or any new empirical result |
| **D — independent forecasting and grid-risk validation** | Not yet available | No prospective validation claimed | Issued forecast-weather vintages, approved BA geographic masks, operator source anomalies, new blind forecast test and validated PyPSA adequacy scenarios |

This distinction prevents a previously reported source statistic from being described as **newly independently reproduced**. The term *reliability* in the working title refers to conditional error and bias diagnostics, **not** verified operational adequacy, reserve risk, event-detection sensitivity or physical grid reliability.

## Introduction and related work

Reliable electricity-demand forecasts are valuable for scheduling and planning, but their quality cannot be reduced to one average error number. The electric-load-forecasting literature provides a long history of benchmark comparisons and stresses the importance of forecast evaluation design: Taylor and McSharry (2007) compared multiple short-term forecasting approaches on European load data, while Hong and Fan (2016) reviewed probabilistic load forecasting, methods of evaluation and reproducible studies. The broader GEFCom2014 synthesis (Hong et al., 2016) further emphasized probabilistic energy forecasting across load and other energy quantities. **These papers provide context, not evidence that the precise retrospective SRP contrast reported here has already been established** [1–3].

Two distinctions are central to this study. First, absolute-error performance averaged over ordinary days does not determine the *sign* of errors on observed high-demand days. Forecast-accuracy metrics summarize different aspects of error distributions (Hyndman and Koehler, 2006); when decisions are asymmetric, conditional underprediction severity and forecast uncertainty should be examined explicitly. Work on proper scoring rules (Gneiting and Raftery, 2007) provides a principled foundation for the **future probabilistic forecast** study, but does not retrospectively turn the present point forecasts into calibrated distributions [4–5].

Second, **realized weather reanalysis is not an issuance-time weather forecast**. ERA5 reconstructs historical atmospheric states by combining observations and model information (Hersbach et al., 2020); its use over the target test period creates a retrospective *observed-weather/hindsight* comparison, not evidence of deployable lead-time skill [6]. Separately, reported BA demand data require source auditing: the U.S. Energy Information Administration's Hourly Electric Grid Monitor documents reported regional/BA electricity-demand data and downloadable regional files [7]. Neither a published EIA series nor an ERA5 grid cell automatically validates the precise historical BA boundary/weather mask adopted in a particular analysis.

Outlier sensitivity is another reason to examine estimator and source-rule choices separately. Huber's foundational robust-estimation work motivates resistance to some forms of contamination, but is **not** a guarantee that a fitted Huber load model has a lower conditional tail-error rate than Ridge or that flagged observations are erroneous [8]. Chronological held-year evaluation respects a natural deployment direction in time, but the specific temporal-validation literature cautions that cross-validation assumptions depend on the forecasting model and dependence structure (Bergmeir, Hyndman and Koo, 2018) [9]. Because 2023–2025 and the extreme strata have already been inspected here, a later blind evaluation must be independently frozen.

**Research gap and contribution.** The contribution is **not** to establish that weather predicts electricity demand, that Huber is universally better, or that mean MAE fails as a general mathematical theorem. It is a carefully qualified empirical *retrospective audit* of whether broad average weather-associated MAE gains can coexist with worse **observed-extreme** performance for one estimator and a different signed-error profile for another, while explicitly tracking training-source sensitivity, episode denominators and the availability of the underlying evidence. The four-BA aggregate context makes the SRP exception visible, but the unarchived date-level predictions, nonblind selection and missing issued-forecast weather restrict interpretation and preclude an operationally validated conclusion.

## 1. Research questions and interpretation

- **RQ1:** Does the average *retrospective* gain from including realized weather generalize to observed high-load days, evaluated on exactly the same original test dates?
- **RQ2:** How do Ridge versus Huber error magnitudes and error directions differ for persistent observed-high-load episodes?
- **RQ3:** How robust are tail diagnostics to event length, independent episode counts and source-flagged original demand records?
- **RQ4:** Which independent source-geography, feature-availability and blind temporal tests are needed before any operational or climate-scenario use?

A high underprediction fraction **conditional on selecting observed high loads** does not, by itself, prove an uncalibrated or unsafe deployment forecast: regression to the mean, noise and selection on the outcome affect this diagnostic. Separately evaluate all-day calibration, ex ante predicted-alert precision/recall and tail-focused loss on a genuinely new forecast-vintage dataset.

## 2. Data and Methods

### 2.1 Study units and sources

We re-examine previously executed, chronological retrospective comparisons for AZPS, BPAT, CISO and SRP. The source series comprised hourly reported BA demand; an earlier archive recorded 210,432 BA×UTC hourly observations and 8,732 complete BA×UTC 24-hour days. Three daily outcomes were constructed from complete UTC days: the hourly maximum (peak), within-day 95th percentile (P95), and mean. **The source observation dates, target construction and test dates must be independently reconciled against recovered original files before full reproduction can be claimed.** No local-time or daylight-saving-day aggregation is inferred from the UTC summary.

Weather inputs were **realized** ERA5 reanalysis for previously chosen candidate BA areas. These values were not issued forecasts available when each demand prediction would have been made. Neither the weather-to-BA geographic attribution nor every source anomaly has obtained independent operational approval. Accordingly, the analysis is a comparison of historical demand-model fits under retrospective weather information, not a real-time forecasting trial.

### 2.2 Chronological fitting and model specifications

The historical design fitted earlier years before evaluating the subsequent held year: training through 2022 for evaluation in 2023; through 2023 for 2024; and through 2024 for 2025. Calendar-only and calendar-plus-realized-weather Ridge specifications produced **72 model-level BA×target×held-year scores**, representing **36 matched calendar-versus-weather held-year comparisons**. Earlier Ridge/Huber event-stratified experiments used separate fitted estimators. Training-year-only monthly weather reference values and feature scalers were described for the original Ridge analysis, but **exact design matrices, estimator hyperparameters and per-fold source membership cannot currently be verified against absent model archives**; this paper does not invent them.

A source-flagged-training sensitivity used a second training rule excluding records marked by the original source QA. It changed training membership, **not** the eligible historical test dates by definition. Whether the two fitted experiments in fact retained identical individual test rows remains to be verified from the originals. We therefore report that contrast as source-reported descriptive sensitivity, without interpreting it as a randomized or causal cleaning effect.

### 2.3 Evaluation estimands

For a fixed BA, target, original fitted estimator and eligible historical test-day observation \(i\), let \(y_i\) be observed demand, \(\hat y^{(C)}_i\) the calendar prediction and \(\hat y^{(W)}_i\) the prediction using calendar plus realized weather. Define the *within-estimator* paired absolute-error contrast

\[
d_i = |\hat y^{(W)}_i-y_i| - |\hat y^{(C)}_i-y_i|.
\]

Negative \(d_i\) indicates smaller weather-augmented absolute error on that paired observation. For an eligible cohort \(G\), the day-weighted conditional contrast is \(\Delta\mathrm{MAE}_G=|G|^{-1}\sum_{i\in G}d_i\). By contrast, the original annual source summaries report the **arithmetic mean of three held-year MAEs**, giving each test year equal weight; these figures cannot be silently substituted for pooled daily MAE when the numbers of eligible days differ.

The signed weather-model error is \(e_i^{(W)}=\hat y_i^{(W)}-y_i\). We define conditional underforecast fraction \(U_G=|G|^{-1}\sum_{i\in G}\mathbf{1}(e_i^{(W)}<0)\), and severity conditional on underforecast as the mean of \(-e_i^{(W)}\) over negatively signed errors. **An MAE contrast does not identify the underforecast fraction**, because absolute errors suppress sign.

### 2.4 Persistent events, sample dependence and selection

Earlier event analyses defined a persistent category as at least two consecutive eligible **UTC dates** within the same BA, held-out year and pre-specified training-defined event category. Event duration classes were 2–3, 4–7, and at least eight days. The earlier duration audit reported **7,626 within-estimator weather/calendar paired event-day records** aggregated into 210 nonempty BA×target×estimator×category×duration groups. The source-defined episode identifiers and all model/date rows are not currently available for independent inspection.

The 7,626 figure is **not the number of independent BA×UTC dates**: fitted estimators, overlapping event categories and different demand targets can reuse a physical date. Independent-source episodes—not individual repeated model rows—are the relevant first clustering level for duration-based summaries, and even geographically distinct BAs may share weather-system dependence. High-demand event selection uses **observed** outcomes and hence supports *conditional diagnostic scoring*, never an issuance-time event-detection rate.

### 2.5 Evidence reconciliation, uncertainty and reproducibility gates

The recoverable numerical evidence consists of three committed source-labelled aggregate CSVs: 12 BA×target annual summary rows, 16 BA×estimator×training-rule peak rows and six SRP persistent-event rows. The versioned audit checks row/key completeness, arithmetic identities, permitted retrospective flags, original Ridge agreement across rounded source tables and reported event denominators. Its success establishes **aggregate consistency**, not authenticity of missing prediction-day archives. Previous week-block percentile ranges were exploratory descriptors only; no newly calibrated confidence intervals or independently replicated underforecast fractions are asserted.

A reproducible per-day reanalysis requires recovering either frozen original ZIP by its independently recorded SHA-256, verifying ZIP content and CRC, mapping source CSV fields to a normalized per-day schema with retained source flags, and reconciling source episodes before recalculating error and sample-size counts. The [Supplementary Methods and provenance matrix](C2_E3_Supplementary_Methods_and_Provenance_DRAFT.md) details formulas, row-count distinctions and the outstanding evidence gates. All 2023–2025 outcomes have already been inspected and must remain *development/post hoc* rather than blind validation. The separate EIA-930 source gate admitted 23 of 24 BA-years; AZPS 2023 failed because two original negative-demand entries were retained. That source-only result **does not admit** the prior ERA5 joins or original E3 modeling cohort.

## 3. Empirical Results (previously executed and now cross-checked)

### 3.1 Mean annual held-year performance

The original chronological held-year scoring reported weather-model MAE improvements for 33/36 individual BA×target×test-year pairs. The source-committed *arithmetic means across three years* improve in 11/12 BA×target groups. These are different denominators: **33/36 folds is not 11/12 aggregate groups**. The exception in the aggregate summaries is SRP daily peak Ridge. Table 1 preserves the original year-average MAEs, which are unweighted means of yearly MAEs, not necessarily the day-weighted overall MAE.

**Table 1.** Original Ridge daily-peak held-year MAE averaged equally across the 2023, 2024 and 2025 test years. All values are MW; source table rounded to one decimal. Negative ΔMAE means lower error with *realized* weather; these are **not issued-weather forecast results**.

| BA | Daily peak calendar Ridge MAE (MW) | Daily peak realized-weather Ridge MAE (MW) | ΔMAE weather−calendar (MW) |
|---|---:|---:|---:|
| AZPS | 612.7 | 500.8 | −111.9 |
| BPAT | 519.2 | 473.7 | −45.4 |
| CISO | 1985.8 | 1867.9 | −117.9 |
| SRP | 1304.8 | 1320.0 | **+15.2** |

The separately committed six-decimal Ridge/Huber peak results confirm SRP's original full-period Ridge difference **+15.178425 MW** and Huber difference **−83.403211 MW**. These are same-estimator weather-versus-calendar deltas. Cross-estimator comparisons are exploratory and not a controlled marginal weather effect.

### 3.2 SRP high observed-load persistence, conditional scoring

**Table 2.** Previously reported SRP observed-high-load duration groups. Episode counts are distinct original within-year segments, **not proof of statistically independent events**. The historical per-day ZIP is unavailable for re-audit; all ΔMAE values are conditional, selected-day-weighted summaries.

| Subgroup | Source episode segments | Event days | Ridge ΔMAE (MW) | Huber ΔMAE (MW) |
|---|---:|---:|---:|---:|
| SRP observed high-load persistence, all lengths | 19 | 142 | **+156.420** | **−290.978** |
| Duration 2–3 days | 8 | 17 | +202.05 | −342.73 |
| Duration 4–7 days | 5 | 27 | +174.50 | −257.43 |
| Duration >=8 days | 6 | 98 | +143.52 | −291.24 |

The 2–3/4–7/>=8-day duration contrasts come from the previously executed, separate episode-duration audit, not this turn's new computation. Source-defined episode segments provide a more defensible initial clustering unit than individual days, but independence of episodes is not established. For example, the 98 days in the >=8-day subgroup arise from only six independent original episode segments. The original full per-day evidence additionally reported underforecast on **100% of these 142 observed-high-load event days** for Huber+realized-weather, and similarly 100% for Huber calendar. That signed-error claim is **not derivable from the GitHub-committed aggregate MAE CSVs alone**; it must remain attributed to the separate prior date-level audit until its complete frozen prediction archive is re-imported and independently reconciled.

The different full-year and observed-extreme cohorts are overlapping but **not interchangeable statistical denominators**. Do not subtract the two tables to estimate an interaction, causal effect, forecast skill gain or external uncertainty interval.

### 3.2a Distinct SRP persistent-event categories: cold, warm and observed high-load

The committed original SRP peak *persistent-event* summary permits a second, different question from the 2023–2025 annual mean-MAE table: whether the same fitted estimator's realized-weather augmentation improves loss **within previously selected persistent event cohorts**. The following source summaries are day-weighted within cohort, and compare the same estimator's paired weather and calendar predictions. They **do not** compare Ridge against Huber on identical estimated losses as a formal model-selection experiment.

**Table 3.** Source-committed SRP peak conditional event-category summaries, compared **within each estimator**. The cold, warm and observed-high-load categories may share physical dates; episode counts are descriptive segments, not independent test replicates.

| Retrospectively identified SRP persistent category | Days | Source episode segments | Ridge ΔMAE MW | Huber ΔMAE MW |
|---|---:|---:|---:|---:|
| Cold temperature tail | 95 | 31 | **−266.066** | **−206.447** |
| Warm temperature tail | 130 | 33 | **+294.857** | **−266.567** |
| High observed load | 142 | 19 | **+156.420** | **−290.978** |

A notable descriptive pattern is that, for both **warm-tail persistence** and **observed-high-load persistence**, the Ridge weather extension raises mean absolute error while the Huber weather extension reduces it. For cold persistence both extensions reduce mean absolute error. Thus a blanket statement that adding historical observed weather always improves extreme-demand predictions would be incorrect even within this small exploratory scope.

The source CSV also preserves exploratory week-block 2.5th/97.5th percentiles: Ridge warm **[+129.131,+469.425] MW**, Huber warm **[−481.470,−71.681] MW**, Ridge high-load **[+59.680,+262.747] MW**, Huber high-load **[−349.764,−234.817] MW**. These are **not formal calibrated confidence intervals**: event days are serially dependent, cohorts can overlap in calendar dates, and 2023–2025 were already examined. Moreover, observed-high-load selection is **outcome-based**, so these estimates cannot be described as an ex ante forecast alert detection rate, independent operational reliability assessment, or climate-change attribution.

The SRP warm-persistence results (130 days / 33 episodes) are not the same cohort as the nonpersistent warm-tail summary in the earlier test-day report. Do not exchange the two sets of error values. Source: `results/source_only/C2_2026_11_26_SRP_PERSISTENT_PEAK_HUBER_RIDGE.csv`, with the actual source-derived six-row evidence independently checked by the committed retrospective audit.

### 3.3 Evidence audit completed December 5

The [successful original-source aggregate crosscheck workflow #47571046703](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47571046703) ran `scripts/c2_e3_existing_retrospective_aggregate_audit.py` over three repository-committed original retrospective summaries. It checked 12 annual BA×target rows, 16 BA×variant×estimator peak rows, six SRP event group rows, signed MAE arithmetic, Ridge consistency across sources, 142 event days/19 episodes and preserved negative results. Published result artifact: `15954007698`. It did **not** refit a model, reconstruct date-level predictions or independently verify the previous underforecast rate.

### 3.4 Source-derived graphical contrast: annual versus persistent-event SRP results

**Figure 1 (source-derived and non-causal).** Weather-augmented minus calendar-only MAE (MW) for the same estimator, displaying Ridge and Huber separately for the original SRP daily peak results and three historical persistent-event subsets: cold, warm and observed high load. Negative values indicate lower absolute error with *realized* candidate ERA5. The annual bar uses the arithmetic mean of 2023, 2024 and 2025 held-year peak MAEs; the persistent-event bars use distinct selected episode/date cohorts. **Annual and event-subset bars are not common-denominator estimates and must not be interpreted as an interaction estimate or a controlled experiment.** The plot is reproducible from the two original committed source-only CSVs by `python -m scripts.c2_e3_srp_real_evidence_figure --root . --out <output_dir>`. Each artifact includes the SVG and the SHA-256 manifest of both source CSVs. The Figure 1 [source-locked GitHub Actions workflow #47587644260](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47587644260) completed successfully with source-summary tests and SVG/manifest generation. Its successful rendering verifies the original aggregate values and plotting pipeline, **not** the unrecovered raw daily predictions or any uninspected forecast skill.

### 3.5 Source-flagged *training* sensitivity: a major SRP Ridge sign reversal

An additional original committed 2026-11-26 experiment compared the previously fitted **original training** specification with a separate `exclude_source_flagged_training_sensitivity` specification. Importantly, this changes the training sample only: it is **not** an observed source-correction, removal of test-set anomalies, matching causal intervention, or certified alternative training policy. We report the source-only held-year **mean of yearly MAEs** and the same-estimator weather-minus-calendar differences below.

**Table 4.** Original peak-load source-flagged-*training-only* sensitivity. ΔMAE is weather minus calendar, averaged across held-out years; the sensitivity column is the change in that contrast between two separately fitted training specifications. **This is not test-row deletion or a causal intervention.** Values are rounded to three decimals.

| BA | Estimator | Original training ΔMAE MW | Exclude source-flagged training ΔMAE MW | Sensitivity change MW |
|---|---|---:|---:|---:|
| AZPS | Ridge | −111.883 | −87.289 | +24.595 |
| AZPS | Huber | −89.227 | −89.489 | −0.262 |
| BPAT | Ridge | −45.432 | −45.432 | 0 |
| BPAT | Huber | −55.658 | −55.658 | 0 |
| CISO | Ridge | −117.920 | −117.920 | 0 |
| CISO | Huber | −104.946 | −104.946 | 0 |
| SRP | **Ridge** | **+15.178** | **−85.054** | **−100.233** |
| SRP | **Huber** | **−83.403** | **−84.823** | **−1.420** |

The SRP Ridge **directional reversal** is important. In the original setting its year-mean calendar/weather MAEs were **1304.840 / 1320.019 MW**, whereas in the source-flag training-sensitivity setting they were **842.520 / 757.466 MW**. The original-source arithmetic separates two simultaneously moving components: the Ridge calendar benchmark changes by **−462.321 MW**, while the Ridge realized-weather model changes by **−562.553 MW**; their *difference of changes* is **−100.233 MW**. It is therefore incorrect to describe this −100.233 MW as the full absolute-error improvement of the weather-augmented model, and the two training variants do not isolate a causal weather effect. The Huber weather-model MAE changed only from **736.300 to 740.463 MW** (+4.163 MW), while its calendar benchmark changed **819.703 to 825.286 MW** (+5.583 MW), producing the relatively small ΔMAE shift of approximately **−1.420 MW**. Accordingly, a publication claim that *weather features always worsen SRP Ridge peaks* is not robust to the documented training-sample rule.

The source archive also records how many of the three held-out test years had lower MAE with realized-weather features. **SRP Ridge increased from 1/3 winning years under original training to 3/3 under the source-flagged-training exclusion sensitivity; SRP Huber remained 3/3 under both settings.** The win-count field does not reveal which individual years changed, the magnitude of each year's errors, whether all source anomalies overlap the altered training folds or whether tests were identical by exact date. Those questions require restoring the original prediction, training-membership and fold-level ledgers. In particular, three inspected years are not an independent replication or a formal significance result.

This finding suggests source-flag sensitivity and robust estimation are scientifically material, but **does not prove anomalous observations caused the change**: the datasets and training procedures need date-level reconciliation, unchanged test-cohort confirmation and original source verification. The 2023–2025 weather is realized candidate ERA5, previously inspected and geographically unapproved; this comparison has no independent confidence interval, no operational issuance-time validity and no causal climate attribution. Source: `results/source_only/C2_2026_11_26_HUBER_VS_RIDGE_SOURCE_IMMUTABLE_DAILY_PEAK_RETROSPECTIVE.csv` (all 16 original records), independently crosschecked by [workflow #47571046703](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47571046703) for the original-setting aggregates.

## 4. Discussion: why lower average error is not a reliability guarantee

### 4.1 Three different questions require three different estimands

The overall, weather-versus-calendar comparison estimates a **retrospective change in prediction MAE** under a specific model, training rule, BA, daily demand target and calendar-held-out year. The annual table averages the three held-year MAEs equally. By contrast, the persistent-event analysis compares **day-weighted conditional MAE** only on subsequently identified runs of observed cold, observed warm or observed high demand. The two estimates are neither evaluated on identical date distributions nor reducible to a single shared effect. Indeed, a model can improve the first without improving the second. This is a change in scoring population, not evidence that extreme-event selection causes a change in forecast skill.

The historical 100%-underprediction statement addresses a third estimand: the **share of selected observed-high-demand event days with negative signed error** for a given model. MAE alone cannot establish its sign, and an overall reduction in MAE does not establish a reduction in underforecast frequency. Because the high-load cohort was selected using realized outcomes, this conditional underforecast rate is subject to outcome-selection and regression-to-the-mean effects; it is not an ex ante event-warning recall, outage probability, reserve margin or reliability risk estimate. The original daily prediction ZIP must be restored to independently recompute it.

### 4.2 Estimator robustness and data-source sensitivity

The committed SRP peak summaries contain an important *descriptive* disagreement: Ridge's original-training annual weather-minus-calendar MAE is **+15.178 MW**, whereas Huber's is **−83.403 MW**. For the separately selected persistent observed-high-load cohort, the corresponding contrasts are **+156.420 MW** and **−290.978 MW**. This agreement in sign *within each estimator across two different cohorts* is descriptive only; the groups overlap, so it is not independent replication. We cannot attribute the differences to Huber loss alone because the fitted models, error distributions and source-inclusion choices have not been audited at individual-row level.

Under source-flagged-*training* exclusion, Ridge's annual SRP contrast reverses to **−85.054 MW**, while Huber's changes only to **−84.823 MW**. The Ridge reversal is associated with large shifts in **both** its calendar and weather MAEs. It would be misleading to credit the entire shift in its weather-minus-calendar contrast to the meteorological predictors. Nor can the source flags be treated as proven bad data without independent evidence from the demand-reporting authority. The experiment identifies sensitivity to an existing training-sample rule, not a causal effect of data cleaning.

### 4.3 How an operational test must differ

An operationally interpretable comparison would require weather features **available at the time of issue**, a dated and frozen model-selection protocol, geographically validated BA-weather mappings, and independent demand observations. The natural prospective baseline is a calendar-only model evaluated on the **same issue times, BA dates and eligible observations** as a calendar-plus-**issued-forecast**-weather model. Outcome-derived persistent-event strata may be reported as secondary conditional diagnostics but cannot replace ex ante alert/threshold metrics. Such a study should predefine signed error, tail-weighted loss and underforecast severity, not use lower MAE as a proxy for adequacy or resilience.

A further downstream PyPSA or climate-scenario analysis would need a separate, validated mapping from demand prediction errors and physically sourced demand to network constraints and weather-related supply conditions. Nothing in the present hindsight demand-model comparison establishes a change in dispatch feasibility, loss-of-load events, transmission stress or SSP-dependent grid outcomes.

### 4.4 Limitations and sensitivity priorities

The interpretation is restricted by (i) **observed-weather hindsight information**, not contemporaneous forecasts; (ii) geographically unapproved candidate BA weather masks; (iii) source anomalies including AZPS negative demand records and unresolved SRP peaks; (iv) **three already-inspected held-out years** with no new independently blind sample; (v) only three committed aggregate CSVs while complete 52,392-row and 7,626-pair original prediction archives are unavailable; (vi) overlapping target/event/estimator observations and serially dependent episode days; and (vii) exploratory week-block percentiles that are **not** calibrated confidence intervals. An apparent contrast between Ridge and Huber should therefore remain a hypothesis for independent prospective testing, not a confirmed universal model ranking.

The order of scientific priority is: restore and hash-verify an original daily prediction ZIP; link extracted source bytes to normalized within-estimator paired rows; reconcile original source flags and independent BA-day/episode denominators; recalculate daily signed-error and duration contrasts; and only then design a newly frozen, issued-weather forecast-vintage evaluation. Each step resolves a distinct evidentiary gap, and passing a synthetic contract test resolves none of the empirical-source gaps.

### 4.5 Matched-date comparison as a required next analysis for the full B paper

The published aggregate source rows show opposite-signed SRP weather-minus-calendar MAE changes for Ridge versus Huber, but those per-estimator summary rows alone do **not** prove the two estimators were evaluated on identical original event-day keys. The new recoverable-source analysis `scripts/c2_e3_b_matched_estimator_contrasts.py` defines a common-support contrast only for exact matches on **BA × UTC date × daily target × event category**, after checking that the source observation, event episode ID and source flag agree. It explicitly counts Ridge-only and Huber-only keys; neither type may be imputed into a paired comparison. For each retained day the cross-estimator quantity is

\[
\delta_i = \left(|\hat y^{(W)}_{i,H}-y_i|-|\hat y^{(C)}_{i,H}-y_i|\right)
-\left(|\hat y^{(W)}_{i,R}-y_i|-|\hat y^{(C)}_{i,R}-y_i|\right),
\]

where `H` and `R` denote the Huber and Ridge estimators. This is a **difference of descriptive within-estimator absolute-error improvements on identical observed days**, not an estimator causal effect or an issued-weather forecast comparison. It must be accompanied by the fraction of eligible BA/date/target/event keys with *both* models, and by the exact number of source-defined episode segments retained after matching. One episode may appear across dates and overlapping event categories, so segment counts remain descriptive rather than independently validated meteorological event counts.

When an original frozen ZIP has been recovered and a row-by-row normalized ledger independently sourced, the analysis may run with a pin to the normalized ledger SHA-256. Merely hashing a user-supplied normalized CSV does not confer frozen-source authenticity. The 7,626 historical within-estimator rows do **not** imply 7,626 cross-estimator matched days. **No new original-data Ridge–Huber matched-date contrast is reported in this draft**; the new program currently has synthetic contract tests only.

## 5. Conclusions

Across four Western U.S. BAs, previously published, chronologically held-year **retrospective** summaries show lower mean daily-load MAE after adding realized candidate-area ERA5 in **11 of 12 BA×target annual groups**. This broad average pattern does not imply uniform benefit in extreme-demand conditions. In SRP daily peak demand, the original Ridge weather specification has **higher** annual mean MAE (+15.178 MW versus its own calendar comparator), whereas the Huber weather specification has **lower** MAE (−83.403 MW). Within a different, retrospectively selected persistent high-load cohort, the corresponding day-weighted contrasts are +156.420 and −290.978 MW. These source-summary contrasts are independently cross-checked; the earlier report's all-day conditional underprediction result is **not** independently reproducible from the available aggregates.

The central, defensible result is a **mismatch between average retrospective error improvement and conditional extreme-event error**, together with substantial estimator and training-source sensitivity. It does **not** establish operational forecast reliability, calibration, model superiority on a blind test, climate-change causality or any future PyPSA scenario result. Recovering the archived original prediction rows and independently testing issued-weather forecasts are essential before stronger conclusions.

---

### Two mutually distinct routes for finishing full B

**Route B1: original-experiment recovery.** Locate any of the three historically SHA-pinned original ZIPs; verify source member integrity, original source-to-normalized schema mapping, and all within-estimator calendar/weather pairs. Replicate the historical 7,626 pair / 52,392 model-row claims and the SRP signed-error and duration assertions. This route replicates an **already inspected** retrospective experiment; it does not create a blind test or validate weather available at forecast issuance.

**Route B2: independently rerun a new study from original source observations.** The repository currently commits only two FERC714 lookup/reference CSVs under `data/source_only/` and one CISO 2024 monthly reference CSV under `data/external_reference/`, not a complete BA×UTC-hour EIA-930 demand and ERA5 joined modeling panel. The existing `src/c2_six_year_hourly_archive.py` requires **72 authentic monthly source manifests and their source CSVs**, and rejects training authorization for its candidate historical geographic proxy. Thus B2 requires new verified source acquisition, source-time/geography qualification, frozen feature definitions, independently checked training and held-out prediction ledgers, and all cohort/episode recomputations. B2 outputs must be given **new study/provenance IDs** and must never be labeled a reproduction of the missing November 26 ZIPs. Because 2023–2025 have been inspected, reusing them cannot establish an untouched blind evaluation.

**Decision gate.** Do not run or claim a fresh four-BA full B empirical model from summary CSVs or FERC714 respondent lookup tables alone. The available repository data support aggregate audits and a transparent feasibility assessment, not first-principles replication. Source-only BA-year quality checks (23/24) do not authorize EIA×ERA5 geography or training use. Both routes require additional authentic data.

## 6. Critical remaining experiments and decisions

1. **Restore full date-level prediction ledger from frozen original ZIP:** `C2_Four_BA_20261126_EventStratified_Ridge_Huber_RealSource_Backtest.zip` (SHA-256 `c2b786d98a9f63043516aedd7144aa2600e2bac1613852597b27c2d0199f2d5e`) and/or `C2_20261126_Persistent_Event_Duration_Signed_Error_Repro.zip` (SHA-256 `ddfd96bde7405a2ea9b28fa9df9cae4897739440614227704f0b246b34b9e0d8`). Confirm CRC, exact SHA, source label uniqueness, paired sample denominators, complete source hashes and event labels; do not create synthetic missing predictions. The original archives are documented in prior reports but were **not discovered among current GitHub Actions run artifacts** in this turn.
2. **Retrospective reliability:** use `scripts/c2_e3_paired_peak_evaluation.py` only after mapping the original ledger schema; report complete BA×year paired denominators, signed mean errors, conditional underforecast fraction/magnitude, and all-day versus frozen-training-P95 tail subsets. Add leave-episode-out and flagged-source sensitivity, with a descriptive episode bootstrap only when >=8 independent episodes.
3. **Temporal integrity:** for any operational claims use actual weather forecast publication/availability timestamps, validated via `scripts/c2_e3_feature_availability_gate.py`; ERA5 target-period reanalysis stays in the hindsight/oracle regime.
4. **Data admission:** reconcile exact EIA original hours and ERA5 spatial/weather manifests, resolve AZPS 2023 negative source data and SRP spike flags with independent operator evidence. EIA source-only 23/24 eligibility cannot unlock E3 training or E4 calibrations.
5. **New blind sample:** 2023–2025 has been inspected. Freeze a future or truly independent held-out region/time block before fitting or choosing Huber based on the reported 2023–2025 results.
6. **CMIP6→PyPSA:** downstream scenarios remain assumption-conditional until historical predictive calibration, BA geographic provenance and grid network input validations pass; no SSP results are claimed here.

## References (verified bibliographic starting set)

[1] Taylor, J. W., & McSharry, P. E. (2007). Short-term load forecasting methods: An evaluation based on European data. *IEEE Transactions on Power Systems*, 22(4), 2213–2219. [Oxford research record](https://ora.ox.ac.uk/objects/uuid:09f33435-6ddb-4fec-bab1-fc15923cecb7).

[2] Hong, T., & Fan, S. (2016). Probabilistic electric load forecasting: A tutorial review. *International Journal of Forecasting*, 32(3). [Publisher record](https://www.sciencedirect.com/science/article/pii/S0169207015001508).

[3] Hong, T., Pinson, P., Fan, S., Zareipour, H., Troccoli, A., & Hyndman, R. J. (2016). Probabilistic energy forecasting: Global Energy Forecasting Competition 2014 and beyond. *International Journal of Forecasting*, 32(3), 896–913. https://doi.org/10.1016/j.ijforecast.2016.02.001.

[4] Hyndman, R. J., & Koehler, A. B. (2006). Another look at measures of forecast accuracy. *International Journal of Forecasting*, 22(4), 679–688. https://doi.org/10.1016/j.ijforecast.2006.03.001.

[5] Gneiting, T., & Raftery, A. E. (2007). Strictly proper scoring rules, prediction, and estimation. *Journal of the American Statistical Association*, 102(477), 359–378. https://doi.org/10.1198/016214506000001437.

[6] Hersbach, H., et al. (2020). The ERA5 global reanalysis. *Quarterly Journal of the Royal Meteorological Society*, 146, 1999–2049. https://doi.org/10.1002/qj.3803.

[7] U.S. Energy Information Administration. *Hourly Electric Grid Monitor: About the data*. https://www.eia.gov/electricity/930-content/about.html (accessed 2026-12-06).

[8] Huber, P. J. (1964). Robust estimation of a location parameter. *Annals of Mathematical Statistics*, 35(1), 73–101. https://doi.org/10.1214/aoms/1177703732.

[9] Bergmeir, C., Hyndman, R. J., & Koo, B. (2018). A note on the validity of cross-validation for evaluating autoregressive time series prediction. *Computational Statistics & Data Analysis*, 120, 70–83. https://doi.org/10.1016/j.csda.2017.11.003.

*Before journal submission: finalize the target journal's citation format and cross-check all final page ranges, issue numbers and author metadata against publisher records. These references are scientific context, not source authentication for the missing prediction ZIPs.*

## 7. Sources / reproducibility map

- [Submission-readiness and claim-to-source traceability matrix](C2_E3_Submission_Readiness_and_Claim_Traceability.md) (P0/P1 evidence gates; current submission blockers).
- [Supplementary Methods, estimands and source-provenance checklist](C2_E3_Supplementary_Methods_and_Provenance_DRAFT.md) (working draft; no recovered original per-day ZIP).
- [Previous 72 held-year score evidence](../reports/C2_2026_11_26_FOUR_BA_ACTUAL_72_EXPANDING_YEAR_RETROSPECTIVE_TEST_SCORES.md).
- [Previous actual test-day Huber/Ridge event audit](../reports/C2_2026_11_26_FOUR_BA_EXTREME_EVENT_HUBER_RIDGE_ACTUAL_TEST_DAY_AUDIT.md).
- [Previous source-only persistent episode and signed error audit](../reports/C2_2026_11_26_FOUR_BA_EPISODE_DURATION_SIGNED_ERROR_NO_RETRAIN_AUDIT.md).
- [Previously frozen prospective admission protocol](../reports/C2_E2_E3_EXTREME_FORECAST_ADMISSION_PROTOCOL_2026_11_26.md).
- [Source-verified BA-year admission boundary](../reports/C2_2026_12_05_E2_SOURCE_GATE_AND_E3_PYPSA_HANDOFF.md).

### Declarations and submission status

This remains a working draft using previously inspected retrospective evidence. Bibliography, full restored per-day tables and data archive, source anomaly adjudication, independent geographic approval and a new true forecast-vintage held-out evaluation are required before describing it as a completed operational forecast manuscript. No new author, affiliation, funding or peer-review details are inferred.
