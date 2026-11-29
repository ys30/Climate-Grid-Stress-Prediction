# C2 E2 — Six-year original ERA5 candidate-area BA exposure dependence, source-locked diagnostic (2026-11-29)

**Real source recomputation executed locally** from the existing 2020–2025 E1 all-BA, all-hour GitHub Actions source artifact (successful [run 43629200989](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/43629200989), artifact ID 14127710411, exact artifact ZIP SHA-256 `bc226839dbd4ababedfe2b4079cb79f06c3b0dd9d9971f3c98b3d27256eaa504`, member gzip SHA-256 `88551b144acfaafb1be1e1a4691cd263101241a3b6def4429c3f099a006419ac`). This does **not** fetch new ERA5 and does **not** certify BA geography. This report complements, does not replace, [earlier real ERA5 spatial mask A/B experiments](E1_EIGHT_REAL_ERA5_SPATIAL_MASK_SENSITIVITY_2026_11_14.md).

## Why this test is necessary

The authentic E1 source uses an **unapproved, historically uncertain 2018 Control Areas polygon-derived candidate BA-area air-temperature proxy**. AZPS and SRP source masks were earlier shown to have ~96.66% spatial overlap *relative to the smaller SRP candidate polygon*, and 2018 masks were not approved for 2020–2025 BA grid operations. High temporal correlation and/or polygon overlap do not imply the two BAs have identical mean temperature, validated grid-demand weighting, independent spatial exposure, or approved borders. The analysis expressly verifies original row-level flags `geometry_historically_approved=False` and `model_training_eligible=False`; if any is changed, the source audit refuses admission.

## Original observations and fully source-hashed execution

The original 2020–2025 hourly ERA5 archive contains **52,608 complete UTC hours per BA**, **210,432 source BA-hour 2-m temperature proxy values**, four candidate BAs **AZPS/SRP/CISO/BPAT**; 2020 and 2024 have 8,784 hours and other years 8,760. All 52,608 timestamps contain all four original candidate BA proxies, with no temperature filling. The new script [`scripts/c2_e2_era5_proxy_dependence.py`](../scripts/c2_e2_era5_proxy_dependence.py) checks original outer ZIP SHA, original inner gz source SHA, 52,608 unique timestamps, 4 BA per timestamp, 2020–2025 calendar completeness, temperature finite range and unchanged not-admitted geography flags. It recomputes matched-hour Pearson correlation, absolute and signed **BA A minus BA B** °C, nearest-rank P95 of |difference| and fractions of hours with <0.5°C / <2°C pairwise temperature distance.

An independently implemented original-archive script and the new source-locked CLI generated identical **42-row CSV output** (six BA-pairs × six years plus full-period rows), verified by exact text diff. **Five local synthetic regression tests passed**; repository [tests](../tests/test_c2_e2_era5_proxy_dependence.py) added to make the error gates repeatable. Do not call these five tests proof of a new original ERA5 source retrieval; the real-source audit is a separate completed local execution.

## Empirical six-year (52,608 paired hour) candidate-BA temperature dependence

| Candidate BA A – BA B | Pearson r | Mean absolute temperature difference | Mean signed A minus B | P95 absolute difference |
|---|---:|---:|---:|---:|
| AZPS – SRP | **0.995953** | **3.721°C** | **−3.721°C** | **5.184°C** |
| AZPS – CISO | 0.950135 | 3.904°C | +3.476°C | 8.605°C |
| AZPS – BPAT | 0.907941 | 10.696°C | +10.673°C | 17.510°C |
| SRP – CISO | 0.950127 | 7.229°C | +7.198°C | 12.355°C |
| SRP – BPAT | 0.906785 | 14.399°C | +14.394°C | 21.115°C |
| CISO – BPAT | 0.941959 | 7.231°C | +7.197°C | 12.831°C |

**Counterintuitive but important:** AZPS/SRP r≈0.996 means nearly identical *hour-to-hour variation*, **not** equal temperatures: the SRP candidate area is ~3.72°C warmer than the AZPS candidate area on average. The same distinction holds year-by-year:

| Year | AZPS–SRP Pearson r | AZPS minus SRP mean °C |
|---|---:|---:|
| 2020 | 0.996582 | −3.599 |
| 2021 | 0.995476 | −3.691 |
| 2022 | 0.995282 | −3.834 |
| 2023 | 0.996192 | −3.841 |
| 2024 | 0.996707 | −3.732 |
| 2025 | 0.995648 | −3.631 |

This is precisely why high cross-BA proxy temporal correlation is **not sufficient evidence for spatial mask equivalence or scientific geography admission**. It is also not evidence that one proxy is physically wrong; one region can be warmer while sharing regional synoptic temperature swings. Strongly shared temporal signals raise identification/collinearity questions for multi-BA weather regressions, particularly when including regional/time fixed effects. Pairwise Pearson correlations calculated from **hourly autocorrelated time series** must not be treated as sample-size-based independence tests or inferential p-values.

## Practical next-step geography admission gate

The existing [geography provenance protocol](../docs/E1_ERA5_GEOGRAPHY_AND_GRID_EXPOSURE_PROTOCOL.md) and [weight validator](../src/c2_ba_era5_weights.py) already require independent signed-off `historical_vintage_reviewed`, `spatial_overlap_reviewed`, `topology_repair_reviewed`, `exposure_interpretation_reviewed` and corresponding references. None were switched to true in this run. The existing [real spatial mask comparison](E1_EIGHT_REAL_ERA5_SPATIAL_MASK_SENSITIVITY_2026_11_14.md) found nontrivial AZPS/SRP A-vs-B differences in sampled true ERA5 hours, but that sparse design alone cannot validate six-year geographic exposure.

**Recommendation:** Before claiming weather-adjusted forecast skill or climate attribution, determine defensible year-specific BA control regions, obtain independent operator/geospatial review and then rerun weather support using at least two period-consistent geographic exposure definitions, keeping forecast and demand source vintage pinned. The current result is **original-source QA of unapproved candidate weather proxies only**.

## Reproducibility

The user-facing package contains the SHA-pinned actual 6-year original E1 Actions ZIP, executed local source and new repository-code-equivalent script, five local tests, the 42-row all-BA-by-year table, and source manifest. No new climatic causal effect, BA-approved temperature, EIA issue-time forecast DF, or PyPSA stress prediction is claimed.
