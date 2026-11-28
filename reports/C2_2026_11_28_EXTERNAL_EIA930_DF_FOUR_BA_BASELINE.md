# C2 E2 — External EIA-930 reported D/DF benchmark cross-check (2026-11-28)

## What was actually retrieved

On 2026-11-28 the public [BA Forecast Scorecard](https://github.com/cardinalgrid/ba-forecast-scorecard) published **2023–2025** BA/year reported forecast-error aggregates for all four C2 BAs. The project README says its data were generated on **2026-11-27**. Exact retrieved GitHub blobs (pin for subsequent reproducibility):

- [`results/ba_yearly.csv`](https://github.com/cardinalgrid/ba-forecast-scorecard/blob/main/results/ba_yearly.csv), blob SHA `95f931ac4ad1a124addc7ecb0b47bd157ce4dc77`
- [`results/ba_monthly.csv`](https://github.com/cardinalgrid/ba-forecast-scorecard/blob/main/results/ba_monthly.csv), blob SHA `195c0a0534e4436b54c4f28bf95b6900921a1dbe`
- [Scoring definitions](https://github.com/cardinalgrid/ba-forecast-scorecard/blob/main/src/ba_scorecard/metrics.py) and [README](https://github.com/cardinalgrid/ba-forecast-scorecard/blob/main/README.md). Citation: Guerra Filho (2026), v0.1.1, DOI [10.5281/zenodo.22697387](https://doi.org/10.5281/zenodo.22697387).

**These are independently published empirical EIA-930 D/DF aggregates, NOT E2 statistics recomputed by this C2 repo.** The separate CISO 2024 EIA API artifact [run 44427373589](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/44427373589) contains independently verified **D only**, not DF.

## External annual results

For each row, values are **published aggregate** scores. MAPE and signed hourly bias are hour-weighted; *underforecast %* refers to the **hour of actual daily peak**, not `max(DF)-max(D)`. Negative bias = underforecast.

| BA | Year | Scored days | MAPE | Hourly bias | Underforecast peak-hour days |
|---|---:|---:|---:|---:|---:|
| CISO | 2023 | 365 | 5.50% | −2.26% | 69.04% |
| CISO | 2024 | **363** | **6.97%** | **−4.51%** | **73.00%** |
| CISO | 2025 | 361 | 8.14% | −6.44% | 80.06% |
| SRP | 2023 | 348 | 2.54% | −0.89% | 74.71% |
| SRP | 2024 | 362 | 3.13% | −1.95% | 80.39% |
| SRP | 2025 | 365 | 3.91% | −2.43% | 86.03% |
| AZPS | 2023 | 365 | 3.45% | −0.65% | 66.85% |
| AZPS | 2024 | 366 | 4.06% | −1.56% | 69.13% |
| AZPS | 2025 | 365 | 10.20% | −6.69% | 72.05% |
| BPAT | 2023 | 365 | 2.04% | 0.00% | 57.81% |
| BPAT | 2024 | 366 | 1.98% | −0.22% | 61.20% |
| BPAT | 2025 | 365 | 2.01% | +0.29% | 53.42% |

CISO 2024 monthly peak-hour underforecast fractions, from the same external source: **July 58.06%, August 48.39%, September 30.00%, October 83.87%, December 93.55%**. This variability does NOT establish performance specifically during our CISO Sept 4–10 observed persistent episode. The worst *single September peak-hour* error in the external monthly table is −23.66%, highlighting why average direction is insufficient.

## Exact data-coverage reconciliation

- Our **real, independently verified CISO 2024 EIA D**: 8,784 unique continuous UTC interval-start hours, 366 complete UTC days; mean 25,504.36 MW.
- Independent scorecard **reported EIA D/DF**: 8,711 *scored hours* and **363 scored days**; mean demand 25,521.99 MW over its scoring sample. The annual values were independently cross-checked against the sum of the 12 published monthly score rows (363 scored days; 8,711 hours).
- The arithmetic count difference is **73 scored-hour units** and three scored days, **not 73 specifically identified missing DF hours**; underlying time aggregation, sample selection and EIA revisions may differ.

The external project uses EIA `Data Date` and at least **20 valid hours/day**, dropping nonpositive D/DF and `DF/D` ratios outside **[0.5, 2]**. C2's standard is **24 paired UTC interval-start hours** per day. Accordingly, these aggregates cannot be directly compared on a day-for-day basis with C2 frozen event labels without acquiring raw DF timestamps and checking alignment.

## Scientific implications

1. **Scorecard novelty is not sufficient**: an independent 2026 project already publishes BA D/DF errors and event windows.
2. The open C2 question is whether *pre-frozen weather-defined persistent high-load episodes* and event duration explain systematic **peak underforecast**, beyond generic month/BA and data-quality effects.
3. Retrieve 2024 H1/H2 official EIA BALANCE ZIPs (or pinned archived PUDL raw ZIPs), verify provenance, and independently check `D` overlap with archived observed CISO D before calculating C2-original D/DF.
4. Report both **forecast-at-observed-peak-hour error** and **difference between two daily maxima**; they are mathematically different. Stratify underforecast by event duration with episode-cluster uncertainty, not day-level independent standard errors.
5. Historical `DF` can be revised; original issue-time vintage remains unverified.

**Evidence status:** Public external CISO/SRP/AZPS/BPAT D/DF aggregates found and documented. **No original raw 2024 DF hour file was downloaded or independently scored for C2 in this turn.**
