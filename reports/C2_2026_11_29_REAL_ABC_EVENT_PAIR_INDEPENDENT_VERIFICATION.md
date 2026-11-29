# C2 E2 — Independent verification: 3 genuine ERA5 A/B/C 2024 event–2023 comparator pairs

**Completed 2026-11-29 US Mountain. Actual empirical findings, not a synthetic demonstration.**

## Verified live GitHub original-source experiment

The previously submitted real public ARCO ERA5 workflow [GitHub Actions run 46295173307](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46295173307) **completed SUCCESS** and uploaded original artifact ID **15324455833**: `c2-e2-real-ERA5-six-day-2024-event-2023-control-ABC-UNAPPROVED`.

Downloaded and independently verified **original Actions ZIP SHA-256**:
`7ae7d87bb3d6d8f4a2e784ca1d20d97d39e905723adc2516785944a912a9d02b`.

The artifact contains:
- `pilot_provenance.json`: original real ARCO ERA5 2m source, **six exact UTC days** (2023-01-19, 2023-07-19, 2023-08-05, 2024-01-11, 2024-07-03, 2024-07-06), each **5,472 original source grid cells/hour**, original pinned geographic weight CSV SHA for A/B/C; all three geographic statuses explicitly **UNAPPROVED**.
- `six_dates_all_four_ba_abc_tmean.csv`: **72 real complete BA × date × A/B/C rows**, 24 actual hourly values per daily mean; six source days × four BAs × three masks.
- `three_frozen_real_e2_pairs_spatial_tmean_comparison.csv`: three previously frozen actual 2024 observed-D P95 persistent-event vs historical 2023 real D/DF control-day comparisons.

**Original spatial weights (separately pinned and independently checked in earlier run):**
A HIFLD 2018 area-weighted `e4e0990cd47e8517d01731231eb4ed3da06649840c99c5e87baadeee7c5b8cb3`;
B Census TIGER 2024 EIA861 county-area `6526de6271ead635293f9d3d7165ea15c3e750a725788eb9b4d5a3d5eb5db0c8`;
C Census county 2020 population-estimates-base `741d9e1b1101b6a018311803dee6e42fda8b5dacf26ccf40e876171383335361`.
C is *not* observed utility load or electricity customer weighting.

## Real independent pair recomputation

Instead of relying on the workflow's own yes/no eligibility fields, the original **72 source daily records were independently reread and actual event-minus-control absolute mean-temperature gaps recomputed**.

| BA | Frozen 2024 event UTC day | Frozen 2023 control UTC day | A HIFLD °C | B county area °C | C county-population proxy °C |
|---|---|---|---:|---:|---:|
| **CISO** | 2024-07-03 | 2023-07-19 | **1.402123** | **0.781458** | **1.643641** |
| **AZPS** | 2024-07-06 | 2023-08-05 | **0.421085** | **0.150741** | **0.246514** |
| **BPAT** | 2024-01-11 | 2023-01-19 | **3.993560** | **3.717238** | **1.816743** |

Note: displayed gaps use six-decimal input daily means. The workflow's own pair output was independently cross-checked against those source daily inputs, with a numerical tolerance of 1e-5 °C.

**Spatial method changes the eligibility of a genuinely selected pair at ±2°C**:

| BA | Temperature tolerance | A HIFLD | B county area | C county population | Eligibility changes by proxy? |
|---|---:|---|---|---|---|
| CISO | ±2°C | eligible | eligible | eligible | No |
| AZPS | ±2°C | eligible | eligible | eligible | No |
| **BPAT** | **±2°C** | **ineligible** | **ineligible** | **eligible** | **Yes** |
| All 3 pairs | ±4°C | eligible | eligible | eligible | No |
| All 3 pairs | ±6°C | eligible | eligible | eligible | No |

This is an **actual observed candidate-spatial-exposure sensitivity** in *one preselected frozen historical pair*. It demonstrates geographic proxy choice can change a matching-caliper decision. It **does not** establish a population effect size or full matching-support rate: the specific pairs were selected under original candidate A ±4°C and are not a random sample; the matching algorithm must be recomputed over all historic candidates for every geographic proxy before comparing aggregate match rates.

### Independent QA and full reproducibility

The user-visible archive `C2_E2_ABC_Real_Six_Day_Independent_Audit.zip` contains:
- Original successful GitHub Actions ZIP, exactly **SHA `7ae7d87bb3d6d8f4a2e784ca1d20d97d39e905723adc2516785944a912a9d02b`**;
- `c2_e2_abc_pilot_independent_audit.py` independent verification source;
- `test_c2_e2_abc_pilot_independent_audit.py`, **5/5 tests passed locally** (ZIP tamper; original frozen dates; exactly one disagreement at ±2°C; geography stays blocked; expected 9 design results);
- `C2_E2_real_ABC_six_day_recomputed_2_4_6C.csv`, **9 actual independent BA × tolerance result rows**.

Whole replication ZIP SHA-256 `df6f5394d5ed694d705a5cbcf8c0db396fa29b22699d05d97d7d2a7ed5419a93`.

**Scientific restrictions maintained:** all three BA spatial exposure masks unapproved; neither true historic operating BA borders nor load-weighted temperatures are measured, and EIA historical reported DF original day-ahead first-issue vintage is not independently certified. No climate-change attribution, statistically independent 72-sample claim, whole-episode effect, or PyPSA grid-stress inference.

## Next genuine research action

Extend **real, same-grid, hourly A/B/C** extraction from six dates to each frozen 2024 event date and all acceptable 2023 historical candidate controls, then use [the already committed no-imputation full-coverage matching comparer](../scripts/c2_e2_spatial_proxy_matching_robustness.py) on truly identical date sets, holding D/DF and load matching rules fixed. Avoid choosing a favorable A/B/C mask based on this one observed BPAT threshold crossing.
