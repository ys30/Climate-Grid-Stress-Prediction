# C2 E2 — AZPS 2023 authentic negative-demand anomaly forensic audit

Observed successful evidence acquisition: [Actions #49596169751](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/49596169751), 2026-12-15 UTC. Note the **workflow succeeded at preserving and auditing evidence**, while the strict annual data QA **FAILED**.

Previous Wave 3 run: [44459004863](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/44459004863), 2026-11-19. The AZPS 2023 job aborted in the original raw EIA-930 intake after reading a nonfinite-or-negative demand at hour-ending `2023-12-19T21`. Other Wave 3 cohorts were successfully sourced.

## Independently refetched official EIA-930 AZPS year 2023

Official EIA RTO region-data source, type D, AZPS. Original hour-ending source values preserved, no absolute-value operation, zero-replacement, winsorizing or interpolation. Timestamp transformation: source UTC hour-ending minus one hour to UTC interval start.

| Measured source QA | Actual observed |
|---|---:|
| Expected UTC-start hours in calendar year 2023 | 8760 |
| Unique original-data hours present | 8760 |
| Missing hour timestamps | 0 |
| Null/missing demand readings | 0 |
| Invalid negative numeric values | **2** |
| Hours with finite, nonnegative demand | 8758 |
| Valid demand hour coverage | **0.99977169** |
| Registered minimum-coverage criterion | 0.98 |
| Duplicate hours | 0 |
| Hour-ending to interval-start mismatches | 0 |
| **Strict annual pass** | **FALSE** |

Exact two observed exceptions:

| Original UTC hour-ending | Transformed UTC interval-start | EIA source raw demand |
|---|---|---:|
| 2023-12-19T21 | 2023-12-19T20:00:00Z | **−21897 MW** |
| 2023-12-28T22 | 2023-12-28T21:00:00Z | **−10944 MW** |

Refetched transformed source CSV SHA256: `fdbb0f8692dc201e0e2f36ee72c7a831255fa86d01800ba639adb61e6dd0054f`. The original raw CSV, raw manifest, transformed CSV, transform manifest, and audited JSON are all kept as machine-readable GitHub Actions artifacts. The audit log explicitly records `pass: false` and `scientific_joint_weather_model_eligible: false`.

**Scientific interpretation:** These are published data-quality anomalies in the retrieved EIA 'D' observations, not proof that physical customer electric demand was negative. Validate with source corrections or operator-record crosschecks. Do not silently treat negative values as legitimate observations or fill them with an arbitrary value. A future, transparently specified *exploratory* row-exclusion sensitivity would be a distinct analysis and would not modify source records.

This issue must not be merged with *geographical* BA-ERA5 admission: HIFLD/CEC temporal/lineage uncertainties persist; weather weights and E3 B2 modeling remain blocked. Likewise, E2 Wave 3's previous published 8/9 **pass** does not magically become 9/9; the previously missing AZPS 2023 forensic evidence is **now acquired but fails strict QA**.

Next: obtain source explanation for anomalous negatives and separately define an explicit, preregistered exceptional-observation handling policy, with no model acceptance until source/geometry/time gates independently pass.
