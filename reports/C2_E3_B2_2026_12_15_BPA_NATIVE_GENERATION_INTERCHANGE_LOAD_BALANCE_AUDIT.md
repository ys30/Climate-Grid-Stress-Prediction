# C2 E3 B2 — BPA native generation/interchange/load identity versus EIA-930 BPAT reporting offset

**Executed 2026-12-15:** [GitHub Actions #49627948734](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/49627948734) — **SUCCESS**.

## Primary source and method

BPA original `WindGenTotalLoadYTD_2023.xlsx`, SHA256 `f24f2bfa3cf6e778e6bc3455c6139ffec687b5f8d6dd4b374c0c4c10cbddfb30`. All 105,120 five-minute rows contain numeric generation by wind/hydro/fossil-and-biomass/nuclear/solar, net interchange, and BPA control-area load. For each native five-minute row the audit computes, without filling absent inputs:

`balance residual = wind + hydro + fossil/biomass + nuclear + solar - net interchange - total BPA control area load`.

Official BPA operational description states total generation equals load plus net interchange:
https://transmission.bpa.gov/business/operations/wind/baltwg3.aspx

Official EIA-930 demand description states demand is derived from metered net generation less interchange and cautions about reporting revisions and pseudo-ties:
https://www.eia.gov/electricity/930-content/about.html

Original source column names and identities are checked in the script. The computations are operator-native source accounting tests, **not** an independent certification of accuracy, source lineage, 5-minute sampling time conventions or BA geographic territory.

## Actually computed results

| BPA source-balance residual | Five-minute observations | 5-min mean MW | 5-min RMSE MW | Max absolute 5-min MW |
|---|---:|---:|---:|---:|
| Generation − net interchange − control-area load | **105,120** | **−0.818832** | **1.527670** | **31.866669** |

All **8,760** native hourly groups contain 12 valid observations. At hour aggregation (diagnostic arithmetic mean of the twelve five-minute residuals), mean remains **−0.818832 MW**, root mean squared residual becomes **0.944931 MW**, with maximum absolute hourly residual **6.664439 MW**.

**Implication**: Within the BPA workbook's own published columns, the principal BA energy-balance relation holds to a fraction of a megawatt in mean residual. The separately established BPA−EIA-930 paired-source mean bias of **−75.09038 MW** on 8,728 observed paired UTC hours is ~92 times as large in absolute mean. The source-internal balance residual is therefore **not a plausible sole numerical explanation for the persistent 75 MW cross-publication difference**, though no causal explanation can yet be assigned.

The two series may share reporting/instrumentation lineage: BPA operator publication and EIA API publication are independent *outlets* rather than proof of independent meter derivation. Differences could reflect aggregation/definition adjustments, reporting vintages or source revisions. The EIA site documents pseudo-tie and dynamic schedule measurement adjustments as possible general differences; there is no evidence in this experiment that those specifically cause the BPAT 2023 discrepancy.

## Missing EIA data remain missing

[The separately verified one-day 24-hour EIA-930 BPAT gap](C2_E3_B2_2026_12_15_BPAT_2023_MISSING_DAY_AND_SOURCE_BIAS_FORENSICS.md) occurs 2023-10-24 07:00Z to 2023-10-25 06:00Z. BPA publishes corresponding values at every listed UTC hour. This is source-context evidence, not authorized imputation. Official EIA historical corrections remain a preferable route to address the original EIA null observations.

## Scientific admission

- BPA vs EIA precise measurement equivalence: **NOT VERIFIED**.
- BPAT year-specific historically authoritative spatial boundary: **NOT ACQUIRED**.
- ERA5 BA exposure/weighting: **NOT AUTHORIZED**.
- E3 B2 historical Ridge/Huber model fitting: **NOT AUTHORIZED**.
- Future SSP climate attribution: **NOT AUTHORIZED**.

Next technically discriminating analysis would inspect EIA's own generation and total net interchange for BPAT 2023 and evaluate an *independent EIA source-native* identity, plus cross-publication reported generation and interchange components. This must use official EIA raw hourly G and TI fields with source SHA/time gates. Avoid inferring precise causality merely from strong demand-series correlation or apparent constant bias.

Analysis artifacts remain in GitHub; manuscript changes local-only.
