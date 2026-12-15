# C2 E3 B2 — BPAT 2023 EIA-930 missing-day and BPA source-bias forensic evidence

**Authentic source run:** [Actions #49627196085](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/49627196085), completed **SUCCESS** on 2026-12-15. This is an **observational, source-only audit**, not a filled hourly dataset, approved BA footprint, ERA5 spatial exposure, or historical prediction claim.

## Original source crosswalk

- Original BPA 2023 five-minute control-area load workbook SHA256 `f24f2bfa3cf6e778e6bc3455c6139ffec687b5f8d6dd4b374c0c4c10cbddfb30`. 105,120 unbroken original five-minute observations, hour sample mean for diagnostics only; original time stamps span 2023-01-01T08:00Z through 2024-01-01T07:55Z.
- EIA-930 BPAT 2023 hourly respondent type D after original hour-ending to UTC-start normalization: manifest-matched converted source SHA256 `3c82e45964daa79972ec4ef9667a42ddb58727bad236d859e98c986fdf4e266b`. Original 8,760 UTC-hour labels exist; 24 of those EIA D values are null.
- Direct 8,728 paired hour comparison; no replacement of any EIA-930 observation by BPA and no extrapolation beyond overlapping original source timestamps.
- Exact two-source measurement equivalence and BPA five-minute sample interval semantics remain unverified.

## One full-day contiguous EIA-930 BPAT demand outage

The **24 missing EIA values form a single uninterrupted 24-hour block**:

- First EIA normalized UTC interval start: `2023-10-24T07:00:00Z`
- Last EIA normalized UTC interval start: `2023-10-25T06:00:00Z`
- The corresponding BPA listed-UTC-hour diagnostic mean load exists at **all 24** timestamps. Actual examples: 2023-10-24T07:00Z **5,251.66667 MW**, 2023-10-24T15:00Z **6,797.16667 MW**, 2023-10-25T01:00Z **7,294.16667 MW**, 2023-10-25T06:00Z **6,004.91667 MW**.
- The machine-readable JSON contains all 24 actual BPA contextual values; the EIA data are still recorded as **missing**. The 24-hour consecutive null block likely reflects source-specific reporting outage, but **neither the cause nor EIA/BPA measurement equivalence has been established**. Do not silently fill these values.

## 75 MW systematic source offset is relatively stable across loads

Across 8,728 valid paired hours, BPA minus EIA:

- Mean **−75.09038 MW**, median **−73.91667 MW**, standard deviation **35.41348 MW**.
- Mean percentage difference relative to EIA **−1.16222%**.
- Linear slope of source difference against EIA hourly load **−0.00196008 MW per MW** (descriptive only, not an inferential causal estimate).

| EIA load quintile | EIA MW range | Hours | Mean BPA−EIA difference (MW) | Mean relative difference |
|---|---:|---:|---:|---:|
| Q1, lowest | 4,397–5,768 | 1,745 | −76.84838 | −1.46364% |
| Q2 | 5,769–6,287 | 1,746 | −69.16452 | −1.14416% |
| Q3 | 6,287–6,786 | 1,745 | −74.37612 | −1.14000% |
| Q4 | 6,787–7,414 | 1,746 | −76.24604 | −1.07454% |
| Q5, highest | 7,415–10,693 | 1,746 | −78.81745 | −0.98894% |

These numbers suggest a **largely additive rather than constant-percentage** difference between the two reporting series over the sampled demand range. However, this is a descriptive interpretation: time-varying source definitions, calendar effects, scheduling, data derivation, BPA aggregation semantics and source changes have not been isolated. The high 0.999326 original unshifted correlation does not prove statistical independence or measurement equivalence.

## Decision, with no scientific promotion

1. **Source integrity:** 24 genuinely missing EIA BPAT demand values remain 24 missing; independent BPA observations demonstrate a separate published series exists during those times. This does not turn EIA coverage into 8,760 valid hours.
2. **Clock:** EIA-930 hour-ending minus one hour verified within own source contract; BPA five-minute timestamp interval interpretation unreviewed. The contrast matches labeled UTC hours without assuming the samples describe the same physical averaging interval.
3. **Bias:** do not subtract/add ~75 MW or use regression to repair EIA values. The expected ~75 MW discrepancy is an empirical characterization of cross-source reporting, not a validated correction factor.
4. **Geography:** no authoritative dated BPAT operational BAA polygon; original HIFLD repair remains disputed; county unions are candidates only.
5. **No model admission:** original source observations do not grant ERA5 area aggregation, E3 B2 Ridge/Huber model training or future climate/PyPSA inference.

## Follow-up that can distinguish reporting semantics

Identify why the BPA 5-minute `TOTAL BPA CONTROL AREA LOAD` measurement and EIA-930 BPAT `D` differ persistently (BPA/ EIA metric dictionaries, meter aggregation, or processing). Obtain operator/reporter verification for the 2023-10-24 UTC 24-hour null window and for five-minute UTC sample start/end semantics. Consider only explicitly labeled missing-data sensitivity after predefined registration and review. No manuscript changes in this GitHub evidence report.
