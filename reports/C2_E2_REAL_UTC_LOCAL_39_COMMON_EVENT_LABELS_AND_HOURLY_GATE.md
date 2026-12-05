# C2 E2 — independently verified UTC versus BA-local 2024 event-roster overlap

**Evidence:** [genuine source-locked event-label overlap GitHub Actions #47493919439](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47493919439) completed successfully. The actual job downloaded frozen original event rosters, applied exactly the original 51 UTC event-day/14-episode and 48 BA-local event-day/13-episode source count gates, computed common BA/calendar-date keys, and uploaded its original result [artifact #15922191832](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47493919439/artifacts/15922191832), original ZIP digest `sha256:65394242521cacbff4dc7b62a6db07d643467e909cd5681e98058abb34710a4d`.

| BA | Original UTC BA-event dates | Original local BA-event dates | Both with same BA/date label | UTC-only date labels | Local-only date labels | Jaccard overlap | Mean local minus UTC archived peak APE (pp), common label only |
|---|---:|---:|---:|---:|---:|---:|---:|
| CISO | 17 | 17 | **12** | 5 | 5 | 0.545 | **−0.534** |
| AZPS | 16 | 13 | **10** | 6 | 3 | 0.526 | **+0.795** |
| BPAT | 18 | 18 | **17** | 1 | 1 | 0.895 | **−0.012** |
| **Total** | **51** | **48** | **39** | **12** | **9** | Do not pool fractions without definitions | Do not pool BA means without specified weights |

The BA-date set union size is 51+48−39 = **60 unique BA-date labels**, with 39 shared labels, 12 UTC-only and 9 local-only. An identical BA+calendar label is **not an identical 24-hour physical EIA-930 measurement interval**. The source sampling reference date is 2024 and local zones derive from PUDL secondary documentation. Mean archived peak APE on matching labels is a comparison of different sets of physical hours and may reflect both peak selection and different forecast-error denominators; it is not a causal effect of timezone assignment and is unrelated to estimated 2024 vs 2023 event-control matched APE *contrasts*.

## Physical source-hour window study submitted

The next independent genuine-source EIA-930 D/DF hourly reconstruction `scripts/c2_e2_utc_local_common_physical_hour_windows.py` uses the pinned original 2024 CISO and AZPS/BPAT data ZIPs and explicitly builds both UTC and BA-local 2024 calendar-date windows from **hour-ending source timestamps and their −30 minute midpoint**, including 23/24/25-hour local days. It checks the exact overlap and disjoint hour subsets for all 39 shared BA/date labels, source completeness, original per-day actual peak MW, original archived DF peak APE, and peak-hour identities, refusing any failure in cross-definition reproduction.

[GitHub CI #47495850628](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47495850628) was submitted but is **not yet verified successful** at this report checkpoint. Its result must be read from actual original job logs and archived source file, not inferred from the expected 17-hour summer PDT overlap. The process cannot assert identical physical days or a pure causal time-boundary effect even after success.

## Manuscript inclusion and scientific safeguards

Add the table as a **cohort-overlap descriptive diagnostic** separate from the original frozen 51-event-day UTC main Table 1 and the new 48-event-day BA-local 54-scenario temperature-matched sensitivity. Keep the previously proven source-hour ERA5 weather coverage and the independently audited 234 event-removal Hungarian reoptimization results distinct; shared date labels alone do not isolate source-hour effects.

Unverified original EIA DF first-issued vintage, historical BA operating-zone boundaries and operationally approved ERA5 candidate proxy polygons prevent any prospective forecasting or climate-change causal inference. The original 51 UTC day/14 episode cohort and 48 local BA day/13 episode cohort remain untouched.
