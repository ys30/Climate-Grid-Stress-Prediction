# C2 E2 — Actual 2024 CISO D vs published D/DF hourly coverage reconciliation

**Executed 2026-11-28; evidence type: real CISO EIA-930 D and independently published external D/DF summaries. Not a C2 raw DF forecast validation.**

## Input provenance

1. Own archived CISO 2024 original EIA API **actual D**: [successful original Actions run 44427373589](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/44427373589), artifact `14486655626`, ZIP SHA-256 `41b32b4fd15c31310871b304d455276a18468138d4458928a2910bb1929fdf9a`. Independently verified derived UTC-start CSV SHA-256 **`375403e3fd278280bf8eb4140661f6dc7ab9102fa7111f2489a05c44f3051d9c`**. Exactly **8,784** unique complete actual-D UTC hours and **366** complete UTC days.
2. Published CISO 2024 [BA Forecast Scorecard monthly results](https://github.com/cardinalgrid/ba-forecast-scorecard/blob/main/results/ba_monthly.csv), GitHub blob SHA **`195c0a0534e4436b54c4f28bf95b6900921a1dbe`**, source snapshot generated 2026-11-27; attribution Guerra Filho (2026), [Zenodo v0.1.1 DOI](https://doi.org/10.5281/zenodo.22697387). The exact 12 monthly score rows were preserved as [external reference CSV](../data/external_reference/CISO_2024_reported_DF_monthly_BA_Scorecard_2026-11-27.csv). These metrics were scored by an **independent project**, not recomputed in C2.
3. [C2 month-level reconciliation script](../scripts/c2_reconcile_ciso2024_real_d_external_df.py) uses actual demand file hash, exact month coverage, duplicate guard, and independent scored-hour/month counts. The same reconciliation was executed locally against the real files; **4/4 local tests passed**, including SHA tampering and duplicate external month rejection.

## Reconciled actual data coverage

| Month | Real D hours | External D/DF scored hours | Count difference | Unscored calendar days |
|---|---:|---:|---:|---:|
| Jan | 744 | 744 | 0 | 0 |
| Feb | 696 | 696 | 0 | 0 |
| **Mar** | **744** | **743** | **1** | **0** |
| Apr | 720 | 720 | 0 | 0 |
| May | 744 | 744 | 0 | 0 |
| Jun | 720 | 720 | 0 | 0 |
| Jul | 744 | 744 | 0 | 0 |
| Aug | 744 | 744 | 0 | 0 |
| Sep | 720 | 720 | 0 | 0 |
| Oct | 744 | 744 | 0 | 0 |
| **Nov** | **720** | **648** | **72** | **3** |
| Dec | 744 | 744 | 0 | 0 |
| **TOTAL** | **8,784** | **8,711** | **73** | **3** |

The external scorecard defines a scored day as having **at least 20 valid hours** after excluding nonpositive and grossly implausible forecast/demand pairs. Its day grouping uses EIA **Data Date**, not necessarily the same **UTC interval-start date** used by C2. These aggregate counts alone **cannot identify any exact absent DF UTC hour** or prove the difference was missing forecast observations: cleaning rules, day definitions and source revisions may contribute. The 3-day shortfall is concentrated in the *published November monthly scored days*, but exact dates remain unknown without raw D/DF.

The external **363 scored days / 8,711 hours** agree with the sum across 12 published month rows. The published full-year CISO 2024 peak-hour underforecast fraction is **73.00%**, from an external sample. It is a **different estimator** from the C2 daily-max difference `max(DF)-max(D)`. In particular September's external peak-hour underforecast share **30%** is not a measured score for the C2 September 4–10 persistent event subset.

## Scientific next steps

- Retain main convention **full 24 paired UTC interval-start hours** for the EIA/ERA5 C2 event score; report 20h external and local-day alternatives as sensitivity checks, never mix them.
- Request/obtain exact original EIA BALANCE raw **DF** for 2024 H1 and H2 with independently verified hashes, then reconcile **(BA, UTC hour ending)** for original D vs DF and report specific unpaired records.
- Score CISO 2024 real P95 episodes by both **actual-peak-hour forecast error** and **difference of maxima**, with dated overlaps and appropriately clustered episode uncertainty. Avoid treating the external monthly 30% September rate as an event-specific result.
- Replicate with SRP, AZPS, BPAT for 2023–2025 only after actual provenance passes.

**Status:** Authenticated actual D verified; external published D/DF monthly benchmarks checked; C2-original paired raw D/DF and event-conditioned forecast skill **not yet available**.
