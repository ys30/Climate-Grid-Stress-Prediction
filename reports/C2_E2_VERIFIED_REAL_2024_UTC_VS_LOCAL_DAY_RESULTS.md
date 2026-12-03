# C2 E2 — SOURCE-VERIFIED real 2024 EIA-930 UTC-versus-BA-local reporting-day sensitivity

**Audit verified:** 2026-12-02. **Reference workflow:** [successful real source run #46984553783](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46984553783). **Interpretation:** source-locked date-window sensitivity; **not** a reanalysis of the 51 original frozen matched events.

## Verified original observations and provenance

The workflow downloaded both original 2024 EIA-930 hourly D/DF archive artifacts: CISO `15291715914` and other BAs `15292129405`. Archive bytes were SHA-256 checked using the previously established original-source bridge implementation. The run completed with all workflow steps successful, including synthetic tests for the local-midnight hour-ending interval rule and the spring/fall DST boundaries. The actual API hourly records included **8,784 UTC hour-ending timestamp keys per BA** in leap year 2024. The source of archived DF values remains retrospective: earliest publication/first-issued forecast vintage has **not** been verified.

The candidate report-zone mapping from PUDL metadata was: CISO `America/Los_Angeles`; AZPS `America/Phoenix`; BPAT `America/Los_Angeles`. Historical applicability has not been independently certified from an official 2024 BA timezone-change log. **Do not change this flag until independently checked.**

Original artifacts: [run #46984553783](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46984553783), archived artifact ID `15661633020`, name `c2-e2-REAL-2024-EIA-UTC-VS-LOCAL-DAY-UNVERIFIED-2024-ZONES`, size **76,145 bytes**, ZIP SHA-256 `be0acfc5d0e9c0b94d90e1bb281e60ac6c82df4413ad345f62ea2283bdeda711`.

## Observed true-data results

The day attribution uses **hour-ending interval midpoint** `t_end−30min`, once in UTC and once converted to BA's PUDL-reported IANA zone. A daily result is complete only if it has all its expected hourly observations and both positive D and DF; the expected local-day count is 23, 24 or 25 hours where appropriate.

| BA | Zone used | Source hourly timestamp keys | UTC-day complete days | Local-day complete days | Same calendar labels with both complete | Same-label observed actual-load peak changes | UTC-to-local hourly interval date changes | UTC-to-local hourly interval month changes |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| CISO | America/Los_Angeles | 8,784 | 363 | 363 | 362 | 348 | 2,690 | 88 |
| AZPS | America/Phoenix | 8,784 | 366 | 365 | 365 | 294 | 2,562 | 84 |
| BPAT | America/Los_Angeles | 8,784 | 366 | 365 | 365 | 213 | 2,690 | 88 |

All rows above were transcribed from the verified workflow's `2024_real_source_reporting_day_summary.csv` output. UTC-to-local **weekday** changes equaled date changes in each BA (CISO 2690, AZPS 2562, BPAT 2690), as expected for integer-hour time zone offsets and a single date boundary. The hour-level disagreement count refers to assigned **calendar labels**, not source measurement disagreement. The peak-change count compares two **different sets of hours with the same calendar label**, not a fixed event's load suddenly changing.

Conditional on both dates complete, the share of same-label windows with changed actual peaks is CISO 348/362 = **96.1%**, AZPS 294/365 = **80.5%**, BPAT 213/365 = **58.4%**. These are *window-definition sensitivity percentages*, NOT causal weather impacts, forecast accuracy degradation, or main-cohort effect estimates.

## Completeness and edges

The original source archive covers the full UTC-interval-start 2024 year. A local operating-day may require an additional hour-ending timestamp from 2025 or an observation from late 2023 at the source boundaries. This explains why 365 local-complete days can occur even when all 366 UTC-defined calendar days are complete. **Do not call these local-day edge-window deficiencies an EIA missing-data error.** CISO's 363/366 UTC completeness reflects the applied positive paired D/DF admission rule and is distinct from reporting-zone calendar edge shifts.

The actual full hourly-day CSV must be checked for which specific CISO dates are incomplete before claiming a physical cause.

## Direct implications for the E2 manuscript

This is a substantive sensitivity diagnostic demonstrating that the *meaning of day* is material. It is **not evidence that exactly 348/294/213 of the 51 original event sample days change**, since those numbers describe all complete 2024 same-label days; the originally frozen event-day cohort has not been reclassified. The original nine scenario Table 1 matching counts and APE values are valid **under their UTC-source day convention only**.

Before any BA-local-day matched-event inference or revision of Table 1, it is necessary to:

1. Confirm each BA's historical reporting-timezone source for the source observation date.
2. Extend source-hour coverage across the 2023/2024 and 2024/2025 year boundaries to avoid truncation of local operating-day intervals.
3. Recompute 2023 local-day historical control pool under exactly the same D/DF hour-ending rule.
4. Recompute the 2024 original event eligibility and episode grouping for local-day intervals, with predeclared event thresholds rather than silently relabeling frozen UTC events.
5. Reaggregate ERA5 hourly interval-start data to identical BA operating-day windows using `t_start+30min` in the verified IANA reporting zone; preserve source geometry's unapproved flags.
6. Re-run local-day matchability and APE contrasts as a **separately versioned analysis**, keeping the original UTC baseline unchanged.

The D/DF first-issued forecast-vintage verification remains unsatisfied, and the candidate A/B/C ERA5 geographic masks are **not** BA-approved. No prospective operational forecasting skill, significance, causal climate attribution or revised original event table is claimed.

## Reproducibility

- Program: `scripts/c2_e2_real_2024_reporting_day_sensitivity.py`
- Workflows: `.github/workflows/c2-e2-real-2024-reporting-day.yml`
- Synthetic guard tests: `tests/test_c2_e2_real_2024_reporting_day_sensitivity.py`
- Artifact outputs: `2024_utc_vs_reporting_local_day_full_audit.csv`, `2024_same_date_label_comparison.csv`, `2024_real_source_reporting_day_summary.csv`, `scientific_admission.json`.
- Verified run: https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46984553783
- Artifact download: https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46984553783/artifacts/15661633020

**Review status:** Verified code execution and provenance, but publication-ready validation of specific missing date identities, original source-zone authority, vintage, and original event cohort realignment remains open.
