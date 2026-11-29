# C2 E2 — Real 2023-to-2024 ERA5 candidate-weather common support for operator D/DF forecast errors

**Independent real source analysis completed 2026-11-29 Mountain;** new GitHub code [`scripts/c2_e2_era5_weather_common_support.py`](../scripts/c2_e2_era5_weather_common_support.py), tests [`tests/test_c2_e2_era5_weather_common_support.py`](../tests/test_c2_e2_era5_weather_common_support.py). The **new weather-matching code ran locally** with **7/7 local regressions passing**, and a second portable implementation recreated the full 48-scenario table with an **identical SHA-256 output** `6dc2e3ed0a3ce3eec928651b02d79475af9c56dc9c42a17d2836185d8357fff9`. GitHub full regression CI was queued at initial report; do not claim it green without independent completion.

## Real sources and admissions

- E1 genuine **2020–2025 public ERA5 2-m gridded reanalysis** and EIA archived D: successful [GitHub run 43629200989](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/43629200989), original ZIP SHA `bc226839dbd4ababedfe2b4079cb79f06c3b0dd9d9971f3c98b3d27256eaa504`; hourly gz SHA `88551b144acfaafb1be1e1a4691cd263101241a3b6def4429c3f099a006419ac`.
- 2023 E2 D/DF authentic API, **successful 2023 job** within run [46220439920](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46220439920), ZIP SHA `bbcb4f280ccbf9ff1ee59b8ede39ecf6d73ecb7bbde259cd3244a2a6bcbeaf03`; 2023 SRP **not admitted** (<350 good days), so excluded.
- 2024 CISO E2 API D/DF successful run [46214863954](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46214863954), ZIP SHA `bd300b907d061bda863c5e2da0b24c653eae7e4de214a656f6aab71f81379d4b`.
- 2024 AZPS and BPAT E2 API D/DF successful run [46217893153](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46217893153), ZIP SHA `e38e2a0ea98b30f7f4da755d13b8ffb4b5dc8754bad71e7197143457172bf0a5`.
- [**2024 original E1/E2 source-vintage cross-check run 46236878162**](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46236878162) **completed SUCCESS** with exact archived ZIP source/hash checks, E1 candidate weather and E2 API D/DF UTC alignment, and full-year daily gates: **1,455 genuine full 24h paired D/DF dates** across four BAs; E1 vs API D discrepancies **CISO 0, AZPS 0, BPAT 56, SRP 1 hours**. For forecast scoring, **only E2 API D/DF** is used; E1 supplies candidate ERA5 weather exclusively.

**Geographic warning:** E1's 2018-derived candidate BA service/control-area masks are still **NOT APPROVED** as period-specific or load-weighted meteorological exposure. Source explicitly has `geometry_historically_approved=False` and `model_training_eligible=False`; the analysis independently enforces those flags. Actual gridded ERA5 data do not make those inferred BA masks correct. This is a **descriptive candidate-weather overlap diagnostic**, not a causal analysis, grid planning forecast or admitted BA weather skill model.

## Methods

Original 2024 observed-D full-year descriptive own-BA P95 persistent episode definitions **unchanged**: CISO 5 episodes/17 original event dates, AZPS 5/16, BPAT 4/18; SRP excluded for incomplete 2024 observed D. Historical 2023 comparator dates from source-verified 24h positive D/DF, ratio-sensitive `0.5<=DF/D<=2` QC, and below 2024 descriptive BA P95. Future-year controls prohibited. The 2024 events are checked against the **verified 2024 ERA5/API bridge daily temperature means** (ERA5 hourly source aggregated into 24h UTC days); each 2023 historical eligible comparator's temperature is independently derived from the same original 6-year E1 hourly dataset.

The fixed 1:1 max-cardinality then minimum-peak + minor-temperature-gap Hungarian matcher requires **same BA**, **exact same weekday**, original actual daily load peak within **10% of the event**, **same calendar month** or **±1 calendar month**, and optionally the absolute difference of **candidate ERA5 daily mean or daily maximum** temperature no greater than **2°C, 4°C or 6°C**. No control date reused. **48 BA × window × temperature-metric × temperature-caliper configurations**; original episode-date denominator retained even when no matching candidate. Distinguish structural zero-candidate days from competition for unique controls. The ERA5 temperature is a **proxy**; neither weather system regime nor actual issue-time weather forecast is certified.

## Real 2024 events matched to 2023 historical controls: 10% peak + exact weekday + ±1 month

| BA | Original 2024 event dates | No temperature caliper | Candidate daily mean ±2°C | ±4°C | ±6°C | Fully matched original episodes at ±2°C |
|---|---:|---:|---:|---:|---:|---:|
| **CISO** | 17 | **8/17** | **5/17** | **7/17** | **8/17** | **1/5** |
| **AZPS** | 16 | **16/16** | **16/16** | **16/16** | **16/16** | **5/5** |
| **BPAT** | 18 | **12/18** | **9/18** | **12/18** | **12/18** | **2/4** |

At ±2°C candidate mean temperature, CISO's **12/17 unmatched days** consist of **10 dates with absolutely zero eligible historical day** even allowing control reuse, and **2 dates competing for scarce distinct analogs**. BPAT's **9/18 unmatched days** have **zero candidates** in all nine cases. At the same 2°C gate AZPS has full 16/16 day and 5/5 episode matching, but the candidate area itself overlaps substantially with SRP and lacks geography admission.

Under strictly **same month** rather than ±1 calendar month with 2°C mean temperature, matches are **CISO 4/17**, **AZPS 10/16**, **BPAT 5/18**; this shows availability of historical analogs is highly sensitive to calendar windows and proxy weather conditions. Daily maximum temperature was independently evaluated too; see all 48 source-derived configurations and event-day candidate rows.

**Interpretation:** candidate thermal common-support failure further constrains already limited peak/calendar overlap for CISO and BPAT. AZPS's better apparent overlap should *not* be read as a weather-exposure approved causal event effect. Error differences only apply to selected matched dates. No p-values or nominal 95% episode-bootstrap intervals are reported here because some calipers retain only 1–2 fully matched episodes.

## Executed reproducibility evidence

Local independent replication archive `C2_E2_Real_2023_2024_ERA5_Temperature_Common_Support.zip` ZIP SHA `bf0b3f82b4eb7b25a57741f09cff9dcbc64fb4b235be79ec95338b711191ae1a` includes four original real Actions ZIPs, the actual executed Python source, **7 passing local tests**, verified 2024 E2 API/ERA5 daily bridge, 2024 events and 2023 QC controls, original-source-proxy temperature cross-matching and all 48-scenario output rows with all **2,448 original event-date/scenario diagnostic rows**.

The 2024 true operator D/DF issue-time forecast vintage remains **unverified**. Event threshold is the retrospective **2024 sample-internal** observed peak P95, not a separately trained 2023 cutoff. This work is not an independent experiment on anthropogenic climate attribution, winter/warm weather causality, or PyPSA resource adequacy.

**Next priorities:** independently review BA service/control GIS boundaries; test alternative spatial ERA5 exposures (single-gridcell, candidate area-average and census-population-weighted sensitivity) before model admission; seek genuine operator DF forecast original issue timestamps; and increase prior-year D/DF cohort plus proper historical event threshold with declared missing-data policy.
