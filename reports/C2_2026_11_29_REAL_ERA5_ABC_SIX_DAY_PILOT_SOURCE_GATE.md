# C2 E2 — Real ERA5 A/B/C spatial exposure: three frozen event–historical-control pairs, source-first pilot

**Date:** 2026-11-29 Mountain. **Pilot submitted to GitHub Actions**, not claimed completed until original public ARCO ERA5 six-day retrieval succeeds. This replaces prior preanalysis-only progress with a real remote-source execution attempt and a locally verified, original-source-weight audit.

## Genuine frozen weight inputs verified from their actual artifact bytes

All three GitHub Actions original source ZIPs were downloaded independently, opened, and checked against **pre-existing frozen inner CSV SHA256 digests**:

| Geography proposal | Real archived source run/artifact | Original inner CSV SHA256 | Original BA–grid-cell records | Per-BA counts (AZPS/BPAT/CISO/SRP) |
|---|---|---|---:|---|
| **A** 2018 HIFLD provisional source geometry and area weights | [run 43548907152](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/43548907152), artifact **14095761221** | `e4e0990cd47e8517d01731231eb4ed3da06649840c99c5e87baadeee7c5b8cb3` | **2,539** | **265 / 1,557 / 662 / 55** |
| **B** EIA-861 county membership / 2024 TIGER county-area proxy | [run 43652340209](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/43652340209), artifact **14136921978** | `6526de6271ead635293f9d3d7165ea15c3e750a725788eb9b4d5a3d5eb5db0c8` | **2,982** | **522 / 1,542 / 819 / 99** |
| **C** Census population **2020 estimates base**, county allocation, 2024 TIGER | [run 43665930801](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/43665930801), artifact **14142580281** | `741d9e1b1101b6a018311803dee6e42fda8b5dacf26ccf40e876171383335361` | **2,982** | **522 / 1,542 / 819 / 99** |

**All twelve BA × mask sets have independently recomputed weight sum = 1.0000000000.** Original A/B/C grid-cell source flags explicitly indicate `exploratory_unapproved_geometry`; neither Census county presence nor population estimates-base should be described as observed BA customer or load weights. This source check is an independent **local result**; no updated BA geography was approved.

## Three true, pre-existing matched E2 event/control pairs (fixed before new spatial analysis)

These were *not selected using the B or C temperature proxy*. From original 2024 EIA D/DF persistent observed-demand events and 2023 prior-only quality-filtered actual D/DF reference days, within ±1 calendar month, exact same weekday, ±10% actual peak, previously matched under candidate A temperature ±4°C:

| BA | Original 2024 event UTC day | Source-qualified 2023 control UTC day | Previously observed candidate A mean-temperature gap |
|---|---|---|---:|
| CISO | **2024-07-03** | **2023-07-19** | **1.402°C** |
| AZPS | **2024-07-06** | **2023-08-05** | **0.421°C** |
| BPAT | **2024-01-11** | **2023-01-19** | **3.994°C** |

Dates and baseline gap values are from the independently executed source-locked [2023→2024 historical ERA5 overlap report](C2_2026_11_29_REAL_ERA5_CANDIDATE_TEMPERATURE_COMMON_SUPPORT.md). The new B/C gap values have **not** been manufactured by applying offsets from sparse sampled ERA5 hours. The chosen BPAT near-threshold pair is a particularly informative *design sensitivity demonstration*, not random selection or an unbiased sample.

## Real ARCO ERA5 retrieval workflow and strict integrity

New [`scripts/c2_e2_real_abc_event_pair_pilot.py`](../scripts/c2_e2_real_abc_event_pair_pilot.py) and [`tests/test_c2_e2_real_abc_event_pair_pilot.py`](../tests/test_c2_e2_real_abc_event_pair_pilot.py) use original frozen A/B/C weight SHA and the already tested `calculate_24` public ARCO source reader, requesting **six exact UTC 24-hour real ERA5 days** selected from three fixed historic pairs.

For each date, the script integrates each original hourly gridded ERA5 2m temperature into **all 3 candidate geography masks × 4 BAs × 24 distinct UTC hours**. It requires the 288 source rows, every **00:00–23:00 UTC timestamp exactly once for each BA/proxy**, known source units, and unchanged scientific `historical_weather_exposure_approved=False`. No missing weather is imputed, and no synthetic temperature becomes observation. The pilot produces **6 dates × 12 BA/mask daily temperatures = 72 BA/proxy-day rows**, plus **3 matched-event/control-pair comparisons** of candidate A/B/C daily mean-temperature differences and indicators of whether ±4°C matching eligibility changes across spatial exposures.

The [source-first CI workflow](../.github/workflows/c2-e2-real-abc-event-pair-pilot.yml) downloads original three 2026 archived GitHub weight artifacts by exact run/name, verifies all SHA, runs focused source-shape tests, then retrieves **new genuine public ARCO ERA5 hourly grids** and publishes results only if they pass all source-contiguity checks. [GitHub run 46295173307](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46295173307) was **queued at report creation**; status must be verified before using any B/C observed-pair values. The original pilot code adds a stricter UTC-hour validation and a corresponding repeated-hour negative test (six synthetic structural tests in the latest version).

## Interpretation boundary

This is deliberately a six-day **pilot**, not coverage for all 51 actual 2024 event dates and the full prior-year control candidate pool. Pilot date selection was informed by candidate A historical matching, so it cannot estimate an unbiased population fraction of changed matches. Even once the source CI succeeds, no historical BA operating-area validation, electricity-load weighting, operator DF first-issue vintage, causal weather impact, or climate change/PyPSA resource adequacy effect follows. A full 2023/2024 A/B/C coverage analysis requires all necessary dates and explicit source-provenance artifacts.

The [predeclared full-cohort matching gate](C2_2026_11_29_SPATIAL_PROXY_MATCHING_ROBUSTNESS_PREANALYSIS.md) remains intact and will reject any incomplete source-period mask.
