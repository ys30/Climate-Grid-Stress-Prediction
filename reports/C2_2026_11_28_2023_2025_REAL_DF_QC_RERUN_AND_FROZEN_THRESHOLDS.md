# C2 E2 — 2023–2025 real EIA D/DF extension: successful 2025, anomalous-source 2023, and 2023→2024 threshold audit

**Verification date:** 2026-11-28 US Mountain / source Actions 2026-11-29 UTC.

## Source evidence

Official EIA hourly-ending `electricity/rto/region-data` was retrieved through [GitHub Actions run 46220056737](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46220056737), parallel four-BA matrix jobs for 2023 and 2025.

- **2025 job: success.** All 48 BA-month EIA API totals and source SHA-256 verified, plus per-BA >=350 complete 24h UTC D/DF-day admission. Artifact `c2-eia930-real-four-ba-2025`, ID **15292944067**, ZIP SHA **`eb2c2515b9e2029c140759979f055f002c25a7abe33ec911a165adc46fd38822`**. Internal source CSV SHA-256 **`aa122339a2e22f117306c5683a0f454e07f7e1f60ccc0bfb7079f741a96f003d`**, 69,792 raw D/DF records.
- **2023 initial job: failed at integrity check, but source retrieval succeeded.** Diagnostic/source artifact ID **15293615710**, ZIP SHA **`c205e18c2c00973562c5f0ba4fb7d9acbc5a558925c84a7e35fb14b4f1b941bd`**. Internal source CSV SHA-256 **`15bd8ca29f566de359d960ee9f3e05d991da7664213c0ffd3e7c1fa179d0ed53`**, **69,692** raw EIA D/DF rows. Independently verified that all **48** BA-month API totals match source CSV records and source manifest SHA matches the raw file. Exactly two **negative actual demand** records cause original verifier to fail: **AZPS 2023-12-19 21:00 UTC hour-ending = −21,897 MW** and **AZPS 2023-12-28 22:00 UTC hour-ending = −10,944 MW**.
- A source/scorer fix was pushed: nonpositive EIA raw readings **remain in immutable original-source byte hashes and source row counts**, but are flagged as *data-quality exclusions* rather than treated as valid forecast pairs. Nonfinite values, tampering, duplicate timestamps, and count mismatches still fail provenance. New regression tests cover negative D/DF and nonfinite handling. A new GitHub rerun was queued; **2023 post-fix CI success has not yet been confirmed** in this report.
- Earlier successful 2024 original sources: CISO [46214863954](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46214863954), SRP/AZPS/BPAT [46217893153](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46217893153).

## Independently recomputed two-year true reported forecast comparison

The daily maximum error `max(DF)-max(D)` uses exactly 24 *positive* UTC interval-start hour pairs per calendar day. Negative signed error = underforecast. An external scorecard's *error at observed peak hour* is a different estimand.

| BA | 2024 scored days | 2024 peak MAE MW | 2025 scored days | 2025 peak MAE MW | 2025 signed mean MW | 2025 underforecast days |
|---|---:|---:|---:|---:|---:|---:|
| CISO | 363/366 | 690.10 | **361/365** | **678.40** | **−240.60** | 61.77% |
| SRP | 360/366 | 160.86 | **361/365** | **185.98** | **−130.53** | 80.06% |
| AZPS | 366/366 | 156.35 | **352/365** | **295.03** | **−95.20** | 52.56% |
| BPAT | 366/366 | 143.72 | **365/365** | **140.84** | **+6.20** | 47.67% |

The 2025 missing/incomplete days were **CISO Mar 9–10 and Nov 2–3 (4)**, **SRP Jun 15–16 and Oct 20–21 (4)**, **AZPS May 20–29, Jul 31, Aug 5–6 (13)**, and **BPAT none**. All the new 2025 values above were independently recomputed from original `score/eia930_df_daily.csv` and exactly agree with its annual summary. CISO signed daily-max mean changes from **+142.04 MW (2024)** to **−240.60 MW (2025)**; no operator-system downgrade or climate cause follows without matching load/weather and source-vintage auditing.

## 2023 provenance-complete but data-quality flagged source

Independent reanalysis of authentic 2023 source using *nonpositive D/DF excluded* (pending post-fix GitHub acceptance) gives:

| BA | 2023 full D/DF days | Raw positive-only daily-max MAE MW | Daily-max MAE after excluding whole days with ANY hourly DF/D outside [0.5,2] MW | Ratio-flagged complete days |
|---|---:|---:|---:|---:|
| CISO | 363 | 619.45 | 619.45 | 0 |
| SRP | **346** | **1,263.77** | **119.19** | **11** |
| AZPS | 363 | 153.50 | **107.77** | 5 |
| BPAT | 362 | 136.76 | 136.76 | 0 |

**CRITICAL: SRP 2023 positive-only source contains obvious extreme ratios**: e.g. observed SRP D **68,520 MW** with reported DF **3,018 MW** at **2023-02-27 00:00 UTC hour-ending**; other SRP anomalous D values 35,000–70,000 MW contrast with forecasts around 3,000–5,000 MW. A total of **12 such ratio-flagged SRP hours across 11 calendar days** change MAE by >10-fold. These data must **not** be interpreted as credible extreme weather or as valid operator prediction skill before official source/BA review. The ratio rule is a *transparent sensitivity*, not proof that every excluded observation is erroneous, and an excluded day changes the comparison cohort.

The ratio sensitivity was also independently applied to 2024 and 2025. For example **AZPS 2024: 156.35 MW on 366 positive-pair days versus 104.15 MW on 362 ratio-clean days**; **AZPS 2025: 295.03 MW on 352 positive-pair days versus 277.82 MW on 351 ratio-clean days**. By comparison, CISO 2024 and BPAT 2023–25 have zero such ratio-flagged complete days. Preserve primary results *and* quality-sensitive results rather than overwriting source or selectively deleting only error-extreme hours.

## Historical event-threshold leakage control

- Added [`scripts/c2_frozen_2023_p95_evaluate_2024.py`](../scripts/c2_frozen_2023_p95_evaluate_2024.py) to calculate a BA-specific 2023 observed-D daily-peak nearest-rank P95 **without 2024 outcomes**, then retrospectively evaluate 2024 D/DF events against that pre-evaluation threshold.
- Fail-closed policy: both 2023 and 2024 observed-D series must each cover **every calendar day's 24 positive hourly values**, otherwise that BA returns `REJECT_INCOMPLETE_OBSERVED_D` rather than silently fitting a quantile on partial data.
- Real data evidence: 2023 observed-D complete dates are **CISO 363/365, SRP 365/365, AZPS 363/365, BPAT 363/365**; the 2024 SRP observed-D has **362/366** complete days. Hence **none of these four BAs satisfies both full-year inputs for this strict one-year P95 holdout pilot**. This is an informative **source completeness blocker**, not a negative statistical result. Publication design must either independently restore D or pre-specify an allowable missing-day rule with sensitivity, rather than claiming frozen-threshold effects from partial data.
- A standalone local version of this pilot with synthetic source test cases passed **3/3** tests, including deliberate rejection of missing training/evaluation hours; **not proof of GitHub CI test execution of the new repository file**. A one-year reference threshold is not a climatological baseline.

## Next decisions

1. Independently verify the post-fix 2023 Actions run, capture its final source integrity QC flags and coverage admission; note SRP may fail the >=350 day gate (346 days) even after repairing the negative-record source verifier.
2. Build a dual outcome policy: archive and report **all BA/year quality screening failure cases**, while admitting CISO/AZPS/BPAT 2023 if sufficient complete pairs; do not block successful BA evidence because SRP fails.
3. Add explicit hourly DF/D gross-mismatch sensitivity and meteorological/month controls, and run BA-/episode-level bootstrap (rather than assuming 24 hourly observations or serial event days are independent).
4. Expand prior-year 2015–2023 D training data to obtain stable history-based thresholds and scientifically defendable missing-D handling. Do not claim verified issue-time DF, prospective climate event prediction or PyPSA causal effects.

A separately packaged independent reproducibility bundle preserves all **actual original Actions ZIPs for 2023/2024/2025**, all processing scripts, 2023–2025 BA/year CSVs, hourly quality flags, original-source SHA-256 checks, and pilot test code.
