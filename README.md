# Climate-Grid Stress Prediction (C-2)

Independent research on historical weather–electricity responses and future climate-conditioned grid stress in the Western US.

**C-1 is frozen.** Source repository: https://github.com/ys30/Climate-Grid-Resilience-Research at immutable commit `6b549a6612f280646389f87bfc35453dd0e5d7dc`. No C-1 result is modified or promoted to observed outage evidence.

## Status (2026-11-26)
Historical EIA-930 × ERA5 data and retrospective four-BA load evaluation now exist, including 2023–2025 held-year Ridge/Huber comparisons, previously inspected source-quality diagnostics, and an original-source persistent-event duration/signed-error audit. **These are retrospective, nonblind comparisons using realized ERA5**; they are not issue-time forecasts, proof of climate causality, CMIP6-driven demand projections or calibrated PyPSA adequacy results.

The latest audit finds that SRP Huber underpredicted observed daily peaks on **all 142 observed-high-load persistent-event days** (19 independent episodes). The MAE difference from the Huber calendar-only comparator may improve with realized weather yet systematic high-tail underprediction persists. Original SRP source spikes and BA weather geography require independent review; no source-flagged anomalies should be silently removed.

**Next-stage frozen design:** [E2→E3 extreme forecast admission protocol](reports/C2_E2_E3_EXTREME_FORECAST_ADMISSION_PROTOCOL_2026_11_26.md). Read the [duration/signed-error audit](reports/C2_2026_11_26_FOUR_BA_EPISODE_DURATION_SIGNED_ERROR_NO_RETRAIN_AUDIT.md). All uninspected future validation, forecast issue-time weather, data-identity and extreme-load reliability gates are explicitly **not yet passed**.

## Scientific tracks
A. Weather-driven historical associations and counterfactual weather normalization; separate long-term anthropogenic climate attribution only when a defensible climate counterfactual is supplied.
B. Out-of-time validated weather–electricity predictions, downscaled CMIP6-driven forecasts, and assumption-conditioned PyPSA stress screens.

Read [protocol](docs/RESEARCH_DESIGN.md) and [source inventory](docs/SOURCE_AUDIT.md). Run `python -m unittest discover -s tests -v` for initial guardrails. No historical data files are stored in this initial commit.

## Executable C2 persistent-event tail audit (2026-11-26)

The standalone standard-library CLI [`scripts/c2_episode_tail_audit.py`](scripts/c2_episode_tail_audit.py) audits **already frozen, pre-labeled persistent episodes and already calculated predictions**. It does **not** fit a model, discover an event, fetch official data, or validate future forecast weather.

Input CSV required headers:
`ba,date,target,estimator,event_category,episode_id,actual_mw,calendar_pred_mw,weather_pred_mw`.
Optional: `source_flag` (1/true/yes/y/flagged). `date` must be ISO YYYY-MM-DD. Provide one row per BA/date/target/estimator/event category. All episode IDs must represent >=2 consecutive days in the same calendar year; invalid inputs fail closed.

```bash
python scripts/c2_episode_tail_audit.py path/to/frozen_episode_pairs.csv results/c2_tail --bootstrap 1200 --seed 20261126
python -m unittest discover -s tests -p 'test_c2_episode_tail_audit.py' -v
```

Outputs: `episode_duration_metrics.csv` and `audit_manifest.json`. Metrics include original and weather-assisted MAE, calendar-versus-weather signed error, underforecast fraction/severity, day-weighted versus episode-weighted delta MAE, and episode-cluster descriptive bootstrap percentiles for >=8 episodes. The audit **does not produce prospective skill or scientifically calibrated confidence intervals**. CI: [C2 episode audit tests](.github/workflows/c2-episode-tail-audit.yml). Executing the CLI requires the genuine archived prediction CSV converted to the specified schema; the code does not fabricate or bundle the original 7,626-row archive.

### Mandatory cross-estimator integrity check (2026-11-26)

Before running the event-duration CLI on any actual archived prediction rows, run the independent same-sample gate. It verifies the same observed load and episode label across estimators for every BA/date/target/category key; detects duplicate model rows, gaps, cross-year episodes, singletons and nonfinite measurements; and records the SHA-256 of the exact CSV examined. This script does **not** establish source authenticity or certify weather geography.

```bash
python scripts/c2_cross_model_integrity.py path/to/frozen_episode_pairs.csv --report results/c2_tail/input_integrity.json
# Only if that exits 0:
python scripts/c2_episode_tail_audit.py path/to/frozen_episode_pairs.csv results/c2_tail
python -m unittest discover -s tests -p 'test_c2_*.py' -v
```

The six integrity-unit tests were locally executed and passed before their GitHub commit; that does not establish that GitHub Actions has passed or that authentic 7,626-row inputs have been audited. Never label synthetic test fixtures as empirical observations.

### Safe one-command C2 episode audit

**Use the validated entrypoint** rather than running the lower-level metrics script on its own:

```bash
python scripts/c2_run_validated_audit.py frozen_episode_pairs.csv results/c2_tail_run_001 --bootstrap 1200
```

The command requires complete Ridge+Huber estimator coverage on every BA/date/target/event-category key, matching observed MW and episode IDs, and contiguous >=2-day episodes. An invalid input is rejected **before new metrics are produced**. A directory already holding `episode_duration_metrics.csv` is rejected to prevent mistaking stale prior output for a new run. Each successful run saves `input_integrity.json`, `episode_duration_metrics.csv` and `audit_manifest.json` with input SHA-256 and retrospective/nonblind evidence label.

**Not an empirical execution:** the new CI fixtures are constructed test examples. The previously described 7,626 paired event-day records and source-flagged SRP peaks must be recovered from the actual archived ZIP before scientific numbers are recomputed. An observed-weather hindcast is not an issue-time forecast. Full source authenticity and geography approval remain pending.

### Snapshot-safe C2 audit gate (2026-11-26 follow-up)

The validated runner now copies the input CSV bytes to an immutable *run-local snapshot* **before** applying integrity checks and computing metrics. Results are staged in a temporary directory and published only after the final manifest and integrity report are complete. If a destination directory exists, or the computation errors, no completed output is published at that location. The manifest includes the SHA-256 of the actual snapshot used for metrics. This protects against changing input between validation and scoring and against partial/stale outputs.

The source-integrity gate also checks that Ridge and Huber have identical source-flag status for matched BA/date/target/event-category records, and refuses unknown flag values. The tests include mismatched flags, absent model rows, existing output folders, and injected computation failure. All tests are synthetic software checks; **they are not historical SRP validation**.

The wrapper's atomic publication was smoke-tested in an isolated local harness, but GitHub Actions success still requires confirmation from the actual repository workflow. The original 7,626 matched event-day records are not included in this repository update.

### Recovering the genuine archived 7,626 event-day pairs

A read-only, **locally unit-tested** archive inspector is available at [`scripts/c2_archive_inventory.py`](scripts/c2_archive_inventory.py). It verifies the ZIP SHA-256, checks each ZIP member CRC, rejects traversal-like entry paths, and reports CSV columns and row counts **without modifying historical source records**.

```bash
python scripts/c2_archive_inventory.py C2_20261126_Persistent_Event_Duration_Signed_Error_Repro.zip \
  --sha256 ddfd96bde7405a2ea9b28fa9df9cae4897739440614227704f0b246b34b9e0d8 \
  --output results/c2_source_inventory.json
```

The SHA above comes from the existing archive report, not from a newly recovered local archive. If the hash mismatches, stop rather than silently switching archives. The expected source analysis includes **7,626 within-estimator matched weather/calendar day pairs**, which are not necessarily 7,626 separate BA/date keys and are not automatically in the new audit-runner schema. The inspector does NOT transform or certify the full input. Only after documenting the actual CSV schema can an explicit, checked adapter be developed. The four archive unit tests passed locally on synthetic ZIP fixtures; original-source archive recovery remains pending.

### EIA-930 four-BA reported forecast benchmark: source retrieval and real-data workflow

New [official-source collector](scripts/c2_fetch_eia930_df.py) retrieves EIA API v2 hourly original values `D` and `DF` in BA × month chunks, verifies the API-returned total, rejects duplicate keys, writes a SHA-256 source manifest, and refuses to overwrite old runs. It **does not** invent or impute missing demand. The four target BAs are CISO, AZPS, BPAT, and SRP. Run with `EIA_API_KEY` from your environment (do not commit this key):

```bash
python scripts/c2_fetch_eia930_df.py results/c2_eia930_source_2023_25 --start-year 2023 --end-year 2025
python scripts/c2_eia930_day_ahead_benchmark.py \
  results/c2_eia930_source_2023_25/eia930_D_DF_hourly.csv \
  results/c2_eia930_df_2023_25 --ba CISO --ba AZPS --ba BPAT --ba SRP
```

Also available: [manual GitHub Actions source-and-benchmark workflow](.github/workflows/c2-eia930-reported-forecast.yml). Configure repository secret `EIA_API_KEY` if required, then dispatch the workflow for the desired complete historical years; it archives raw export, source manifest, daily metrics, incomplete-day waterfall, and output manifest. The offline collector tests require no API access. **No live EIA extraction or operational skill number is claimed from adding this code/workflow.**

EIA publishes values using the hour-ending convention (source: https://www.eia.gov/electricity/930-content/about.html). Our initial daily metric is a complete **UTC** 24-hour demand peak, *not* BA-local operating day. Distinguish the historical reported DF series from a verified original forecast issuance vintage; ERA5 realized-weather predictors remain hindsight inputs. External acquisition is blocked in the current isolated environment, so independent BA-year data coverage and comparisons to the 142 SRP event dates are still pending.

### EIA-930 complete UTC day correction and BA-year coverage (2026-11-26)

The API `hourly` frequency is UTC; the original BA reporting view can use BA-local time. The EIA record is hour-ending. Therefore a **complete UTC date** requires hour-ending stamps `01:00` through **next day's `00:00`**. Earlier collector monthly windows `01T00..lastT23` missed the final complete UTC date of every month and included a previous-month spillover hour. The collector now requests `month-01T01..next-month-01T00` inclusive. See [EIA's technical documentation](https://www.eia.gov/opendata/documentation.php), [EIA-930 reporting notes](https://www.eia.gov/electricity/930-content/about.html), and the [collector](scripts/c2_fetch_eia930_df.py).

The new [BA-year coverage scorecard](scripts/c2_eia930_coverage_scorecard.py) distinguishes complete 24-hour paired days, incomplete days, and **entirely absent dates** (which do not appear in either daily output CSV). It reports coverage denominator of 365/366 days, annual daily-peak MAE, mean signed bias and high-load-underforecast fraction computed only for complete observed days, and marks every partial BA-year explicitly. The manual [real-data workflow](.github/workflows/c2-eia930-reported-forecast.yml) now archives `ba_year_coverage.json` along with raw hourly input and daily benchmark. Tests added for leap years, month-boundary exact 24-hour windows, missing whole days and duplicate dates.

No real-data retrieval, GitHub Actions success, or operator forecast performance is inferred from these software changes. For a BA's **local operating-day** evaluation, timezone/DST (23/25-hour days) must be treated separately rather than treating the UTC calendar day as an operational definition.

### Automatic real-source pilot: SRP July 2025

An [SRP July 2025 EIA-930 D/DF pilot workflow](.github/workflows/c2-eia930-srp-pilot.yml) was added. A push touching that workflow or the two related source/benchmark scripts triggers it automatically, with an independent manual dispatch option. It **first** runs offline parser tests, **then** requires the repository's `EIA_API_KEY` Actions secret, downloads one month of original hourly D and DF for SRP, scores daily peaks, and checks for at least 25 complete UTC days out of 31. All available pilot artifacts are uploaded even if later steps fail. The pilot is an API/data-alignment acceptance test, **not** an independent validation of model skill or the 142 historical SRP event days.

To limit source acquisition rather than treating missing configuration as scientific negative evidence, `scripts/c2_fetch_eia930_df.py` now supports `--month 7` and fails with an explicit missing-key error before requests. The EIA API documentation requires a registered API key: https://www.eia.gov/opendata/documentation.php .

**Gate remains open:** no authentic hourly source download, BA coverage, or verified GitHub Actions pass has been observed in this chat. Review the Actions execution result and `pilot/source/source_manifest.json` plus `pilot/daily/eia930_df_daily.csv` before reporting a real value.

### Source authenticity gate for official EIA-930 pilot (2026-11-26)

The SRP pilot and four-BA workflow now run [`scripts/c2_verify_eia930_source.py`](scripts/c2_verify_eia930_source.py) **before** computing any D/DF scorecard. This checks the saved source CSV SHA-256 against the original retrieval manifest, exact record counts against API totals and each BA×month export, proper UTC hour-ending month assignment (including a first-of-next-month 00:00 record), duplicate keys, permitted respondent/type values, and invalid values. A failure stops the scoring workflow; available pilot artifacts can still be inspected to diagnose it.

The verifier has [five synthetic fixture regression tests](tests/test_c2_verify_eia930_source.py), incorporated into the CI workflow. A separate regression guard ensures blank/null EIA hourly values mark incomplete UTC days rather than crashing or being silently treated as zero.

This validates the *integrity of the downloaded file against its manifest*, **not** the true original forecast issuance vintage or the truth of reported EIA data. No successful live pilot, final BA-year performance estimate, or empirical 142-day join is claimed until the official workflow produces and retains its actual output.

### SRP pilot failure diagnosis and official non-API source option

The [SRP July 2025 live pilot](.github/workflows/c2-eia930-srp-pilot.yml) now writes `pilot/diagnostics/step_outcomes.json` and a GitHub Actions step summary with **which stage failed**: API-key preflight, original data fetch, source manifest verification, 24-hour scoring, or coverage gate. The artifact upload runs even on error. These diagnostics intentionally never expose the value of `EIA_API_KEY`.

**Before concluding an API bug:** first inspect the exact failed step. In particular, a missing `EIA_API_KEY` repository Actions secret is a configuration failure, not an observed electricity-data quality failure. Push-triggered run conclusions cannot be recovered from a commit status with an empty status array.

**Official alternative without API requests:** EIA also offers six-month `Balance` CSV downloads on the [EIA Hourly Electric Grid Monitor / About EIA-930](https://www.eia.gov/electricity/930-content/about.html). Balance files include actual hourly demand and day-ahead demand forecasts; archive the original downloaded CSV and hash, then explicitly map its clock fields and BA identifiers into the normalized `period,respondent,type,value` format. The six-month raw file is **not** automatically the same API schema and should never be passed to the normalized scoring script without checking those mappings. A manual downloaded balance CSV is a real-data alternative if GitHub secrets or EIA API access remain unavailable.

Current CI caveat: workflow code is committed, but this conversation has not retrieved the actual push-run job logs or produced genuine EIA-930 pilot source artifacts, so the real root cause and successful pilot status remain unconfirmed.

### EIA-930 pilot failover update: official public bulk Balance archive

The [SRP July 2025 pilot](.github/workflows/c2-eia930-srp-pilot.yml) now has two **real**, EIA-origin source routes: (1) official EIA APIv2 when the GitHub Actions `EIA_API_KEY` is configured and collection succeeds; (2) the **public, keyless** EIA six-month `EIA930_BALANCE_2025_Jul_Dec.csv` archive when the API key is absent or the API fetch fails. The second source is documented on the [official EIA-930 About page](https://www.eia.gov/electricity/930-content/about.html).

The [bulk adapter](scripts/c2_fetch_eia930_bulk.py) explicitly maps `Balancing Authority`, `UTC Time at End of Hour`, `Demand (MW)`, and `Demand Forecast (MW)` to normalized `period,respondent,type,value`. It filters one BA and one **complete UTC** month, preserves null demand/forecast values as missing (never zero), retains the **original six-month EIA CSV bytes** along with normalized rows, and publishes hashes for **both**. [Source verification](scripts/c2_verify_eia930_source.py) checks the original raw bulk SHA-256 and normalized dataset SHA-256; **a bulk manifest never fabricates API pagination totals**. The source's `origin` is always recorded, allowing results to be separated by original API vs six-month CSV provenance. Code failures remain explicit and scored results cannot be published until the integrity gate passes.

Local source CSV replay without an API key:
```bash
python scripts/c2_fetch_eia930_bulk.py results/srp_july_2025 \
  --year 2025 --month 7 --ba SRP --bulk-file /path/to/EIA930_BALANCE_2025_Jul_Dec.csv
python scripts/c2_verify_eia930_source.py \
  results/srp_july_2025/eia930_D_DF_hourly.csv \
  results/srp_july_2025/source_manifest.json
```

This change addresses a **known dependency risk** (API key availability / API collection failure) without claiming it caused the previously observed failure. The current chat still has not retrieved the actual push-run logs or executed a successful live EIA request; the latest public bulk route must pass the GitHub workflow and be checked against its uploaded original-source artifact before any empirical findings are reported.

#### SRP pilot operational failure recovery (follow-up)

After repeated uninspectable push-run failures, the July 2025 SRP pilot now **does not require an EIA API key**: it attempts API ingestion only if a secret is present and automatically falls back to EIA's public historical `EIA930_BALANCE_2025_Jul_Dec.csv` when the API step is skipped or fails. The optional API attempt has a **180-second limit**, leaving runtime for the public fallback; repeated pushes cancel older in-progress pilot jobs. A passing downstream score is gated on the source manifest and complete UTC-day requirement, not on availability of the API secret.

Bulk workflow output preserves the original six-month raw CSV, derived SRP one-month normalized D/DF CSV, both SHA-256 hashes, manifest, source verifier report and daily scorecard. If both API and public EIA download fail, the workflow should still **fail visibly**, with per-step status diagnostics, rather than fabricate an EIA result. Run-level success and true empirical results remain unconfirmed until actual Actions logs and artifacts are inspected.

### SRP pilot: API validation failure now triggers source failover

The SRP July 2025 pilot's API path now includes **both** source acquisition and integrity verification within its guarded stage. A transport failure, timeout, incomplete API file, mismatched SHA-256, or BA/month provenance check failure triggers a fallback to official public `EIA930_BALANCE_2025_Jul_Dec.csv`. An unsuccessful partial API export is retained under `pilot/failed_api_source/` for diagnosis, rather than discarded. The **selected** source (API or bulk) still has to pass the independent verifier before scoring. The script does **not** treat failed API source verification as valid empirical data.

Source acceptance, full 24-hour UTC days, missingness, and nonblind forecast-vintage cautions remain the same. GitHub Actions successful completion and new genuine EIA demand-forecast metrics have not yet been independently observed here.

### July 2025 full-month synthetic integration gate

The new [`tests/test_c2_eia930_full_month_pipeline.py`](tests/test_c2_eia930_full_month_pipeline.py) exercises the **complete** EIA-930 bulk fallback chain on generated *synthetic* SRP data: original BALANCE CSV (744 UTC hour-ending stamps × D/DF = **1,488 normalized rows**) → byte-preserving archive/source checksum → normalized CSV → independent manifest verification → 31 complete UTC calendar days → daily peak and signed-error calculations → annual BA coverage waterfall. A second case deletes the August 1 00:00 UTC hour-ending record and requires July 31 to be marked incomplete, not fabricated as a complete day.

The synthetic integration gate now runs in **both** the C2 regression workflow and the live SRP pilot **before** any official source download. It makes no statement about authentic SRP demand, observed operational forecast error or the reported 142 event days. Full remote CI green status remains unverified until the actual Actions log is available.

### Latest EIA-930 pilot failure-recovery guard (2026-11-26)

Two concrete workflow defects were corrected. First, an API retrieval can pass raw-file checksum and monthly row-count checks while still having fewer than 25 **paired, complete** July 2025 UTC days. The [SRP pilot](.github/workflows/c2-eia930-srp-pilot.yml) now runs the day-level pairing/coverage preflight **inside the recoverable API stage**; insufficient API coverage triggers the public BALANCE CSV fallback. Failed API normalized source and scored-day diagnostics are retained in `pilot/failed_api_source/` and `pilot/failed_api_daily/`, not used as real source evidence. The selected fallback must still pass source integrity and final coverage before any pilot success.

Second, consecutive small pushes previously set `concurrency.cancel-in-progress: true`, meaning ongoing long-running EIA downloads could be canceled whenever an unrelated fix triggered the workflow again. The pilot now uses a branch-specific concurrency group with **`cancel-in-progress: false`** so later pushes are queued rather than canceling in-progress pilot runs.

Current fact boundary: the local archived collector unit-test subset passed 5/5; full *latest* repository CI and the authentic SRP official-source pilot have **not** been confirmed passing from an actual push-run log or artifact. Do not mistake synthetic/incomplete-year scorecards for real EIA results.

### SRP July EIA-930 pilot: independently tested quality gate (2026-11-27)

The [`c2_eia930_pilot_quality_gate.py`](scripts/c2_eia930_pilot_quality_gate.py) now enforces the **same** source-month and complete-hour coverage acceptance rules on both API ingestion and official bulk BALANCE fallback. Unlike a simple count of scored rows, it identifies complete vs incomplete vs entirely missing UTC dates; rejects duplicated day classifications and false complete days (`paired_hours != 24`); checks that the selected BA/month exists in the source manifest; and writes `quality_gate.json` with the true 31-day denominator and source origin.

It is invoked **before API acceptance** (so insufficient API coverage triggers the official bulk fallback), and **after selected-source verification and final daily scoring**. The [six synthetic fixture tests](tests/test_c2_eia930_pilot_quality_gate.py) were executed locally and passed 6/6, alongside Python bytecode compilation. This is not a claim about actual 2025 SRP demand observations or a green remote run.

Authentic EIA file still needs retrieval via GitHub Actions. The official EIA public six-month CSV endpoint is an opaque binary download; the isolated local execution environment cannot resolve `www.eia.gov` DNS. Until a validated official EIA raw file and uploaded workflow artifacts are available, SRP performance statistics remain **not verified**.

### Strict distinction: accepted SRP pilot versus complete UTC source month (2026-11-27)

The [pilot quality gate](scripts/c2_eia930_pilot_quality_gate.py) records `admission` as `REJECTED`, `PILOT_ACCEPTED_PARTIAL`, or `FULL_MONTH`. The pilot's operational smoke-test floor remains **25 of 31** complete and paired UTC days; **25–30 days is explicitly partial**, and full July coverage means **31 of 31** paired UTC days with zero duplicate or malformed day classifications. The boolean `complete_utc_month` indicates **coverage only**; it does not certify genuine issue-time forecast vintage, respondent truth, BA geospatial validity, climate causality, or deployable model skill.

To require full coverage in an independent dataset admission check, run:
```bash
python scripts/c2_eia930_pilot_quality_gate.py \
  pilot/daily/eia930_df_daily.csv pilot/daily/excluded_days.csv \
  pilot/source/source_manifest.json --ba SRP --year 2025 --month 7 \
  --min-days 25 --require-full-month --output pilot/daily/strict_month_gate.json
```
The [SRP pilot workflow](.github/workflows/c2-eia930-srp-pilot.yml) prints the observed admission level in the Actions step summary **only after** final quality-gate success. The latest quality-gate code and seven synthetic tests were run locally, 7/7 passed; the actual EIA source download and GitHub push-workflow result remain unverified in this chat. This is not a claim of a scientific forecasting result.

### EIA-930 public source download hardening (2026-11-27)

The [six-month official BALANCE downloader](scripts/c2_fetch_eia930_bulk.py) now makes **at most three attempts** to retrieve a source file on transient HTTP/network errors, rejects empty files and obvious HTML error pages, deletes partial downloaded files before retrying, and refuses to overwrite a pre-existing raw input. The downloaded source still must pass both normalized/source SHA-256 verification and the July coverage gate; retrying is **not** a substitute for checking EIA data integrity.

New [HTTP failure-mode unit tests](tests/test_c2_eia930_bulk_download.py) cover failure then valid retry, HTML response, empty response, and overwrite prevention. The corresponding download/retry behavior was also reconstructed and exercised independently in a local isolated smoke test (4/4 passed); the repository test file is now included in the CI regression and SRP pilot prerequisites. **Do not interpret this local smoke test as a successful remote GitHub Actions run or as empirical SRP demand-forecast performance.**

Authentic EIA source data have not been fetched by this local environment due to DNS resolution failure. A real run artifact and job log are still required to complete E2 official-source validation.

### Verified EIA source-header preflight (2026-11-27)

The keyless official EIA six-month BALANCE download previously rejected only empty responses and overt HTML errors. It now also opens each downloaded source as UTF-8-SIG CSV and **requires the four exact columns** `Balancing Authority`, `UTC Time at End of Hour`, `Demand (MW)`, and `Demand Forecast (MW)` before accepting the HTTP retrieval. Missing columns cause the raw file to be discarded and the bounded retry path to be used. This prevents a non-HTML error/changed export schema from masquerading as successful source acquisition.

The updated [offline downloader regression tests](tests/test_c2_eia930_bulk_download.py) cover a valid header after a transient network failure, missing expected header, HTML, empty response, and no-overwrite. A local reimplementation of the same download/header-check code passed **5/5** tests; full new GitHub Actions execution and a genuine EIA-930 source-file run remain unverified. **This is source-format verification, not model skill validation.**

### Third real-source EIA-930 fallback: pinned PUDL/Zenodo archive (2026-11-27)

New [`scripts/c2_fetch_eia930_zenodo.py`](scripts/c2_fetch_eia930_zenodo.py) adds a **third** independent source for the SRP July 2025 pilot when both EIA API and EIA's direct six-month CSV cannot be retrieved. Catalyst Cooperative's PUDL raw EIA-930 archival dataset is pinned to [Zenodo record 22215263](https://zenodo.org/records/22215263), file `eia930-2025half2.zip` (published **MD5 `48cf49085d90c80c60d9fd38a65caa49`**). Its archive includes the EIA original bulk file `eia930-2025half2-balance.csv`, which is explicitly selected rather than inventing another internal ZIP filename.

The new adapter checks the downloaded ZIP against the Zenodo-published MD5, checks ZIP member structure and CRC, retains the exact original ZIP and original `balance.csv` plus normalized D/DF, records SHA-256 hashes, and marks source origin **`pudl_zenodo_raw`** (distinct from `bulk` and `api`). The source verifier requires BOTH the archived ZIP and extracted original CSV to remain consistent with the manifest. The [SRP Pilot](.github/workflows/c2-eia930-srp-pilot.yml) attempts the sources in the following order: EIA API (only when configured) → EIA public six-month BALANCE CSV → independently hosted PUDL Zenodo snapshot, then demands the exact same source integrity and completeness gate. A failed third source **still fails** the pilot; it does not permit synthetic results.

An offline [Zenodo source test suite](tests/test_c2_fetch_eia930_zenodo.py) uses artificial in-memory ZIPs to exercise archive checks, the conversion pipeline, raw retention, MD5 mismatch, tampering and invalid member structure. **Code and tests are committed, but a successful live GitHub run and authentic archived July 2025 SRP forecast values are not yet confirmed in this conversation.** These public historical D/DF observations are a reported-forecast retrospective benchmark, not verified original issue-time vintages or validation of realized-ERA5 model deployability.

### EIA source quality controls and research gap (2026-11-27)

The [bulk raw-quality audit](scripts/c2_eia930_bulk_quality_flags.py) runs on the **retained original six-month BALANCE CSV**, not on synthetic normalized hourly rows. It identifies missing observed/forecast values, populated `Demand (MW) (Imputed)` source cells, `Demand (MW) (Adjusted)` values that differ from original demand, and gross forecast/demand ratios outside 0.5–2.0. These are **separate diagnostic flags**: the audit makes **no automatic row exclusions** and therefore cannot silently improve an operator's score. UTC hour ending `2025-08-01 00:00` is attributed to July 31; per-date counts support subsequent flagged-hours sensitivity analysis.

The EIA published header schema and numeric handling were cross-checked against the independent public BA Forecast Scorecard implementation, including its EIA-930 sample header: https://github.com/cardinalgrid/ba-forecast-scorecard . That project already provides an operational baseline for many BAs, so **an EIA day-ahead forecast scorecard alone is not C2's research novelty**. C2 focuses on conditionally persistent high-load weather regimes, observational-weather information boundaries, out-of-time generalization and climate-to-grid stress transfer. The public scorecard's gross mismatch ratio screen motivates a *flag-only* initial audit rather than substituting cleaned values or quietly dropping outliers.

The raw flag module has **7/7 locally executed synthetic unit tests**, including imputed/adjusted demand, ratio mismatch, duplicate UTC hour, missing DF, and boundary-hour attribution. It is called in the SRP pilot **only when the public EIA bulk route actually succeeds**; an API or other archive path is not presumed to contain the identical raw BALANCE columns. The full latest GitHub Actions and authentic 2025 SRP forecast metrics still require inspection of their real run artifacts.

### 2026-11-27: repair third-source PUDL/Zenodo admission

A real workflow inconsistency was corrected: the [pilot admission gate](scripts/c2_eia930_pilot_quality_gate.py) previously accepted only provenance labels `api` and `bulk`, while the [pinned raw EIA archive fallback](scripts/c2_fetch_eia930_zenodo.py) correctly emits `pudl_zenodo_raw` after independent original ZIP and source checks. This caused a **false rejection even when the third-source download and source verifier succeeded**. The admission gate now accepts exactly these three documented provenance labels, not arbitrary external ones. Two source-origin regression cases were added to [the pilot quality-gate tests](tests/test_c2_eia930_pilot_quality_gate.py).

An isolated local reproduction of the updated gate with four cases (pinned archive full-month acceptance; unknown provenance rejection; partial-month pilot admission; below-threshold rejection) passed **4/4**. This is software validation, not a live GitHub Actions pass or an observed EIA score. The SRP pilot also now runs the raw EIA imputed/adjusted-demand diagnostic for a successful Zenodo route, because its extracted `EIA930_BALANCE_original.csv` uses the same EIA BALANCE schema as the direct public bulk route. No rows are automatically excluded by this diagnostic.

**Real-data status remains unresolved until the actual successful Actions run artifacts are downloaded and checked**. An empty commit-status array is not a confirmed CI pass.

### E2 SRP flagged-day sensitivity of reported day-ahead peak errors (2026-11-27)

The new [`c2_eia930_flag_sensitivity.py`](scripts/c2_eia930_flag_sensitivity.py) joins the canonical **complete-UTC-day** SRP EIA-930 reported D/DF daily scorecard to **raw** BALANCE flagged dates emitted by [`c2_eia930_bulk_quality_flags.py`](scripts/c2_eia930_bulk_quality_flags.py). It saves both `quality_tagged_days.csv` and `quality_sensitivity.json`. Three groups are reported independently: (i) **all scored complete days** (retained unchanged), (ii) days with **no source quality flags** in this audit, and (iii) days with **one or more flags**. All three report sample denominator, peak MAE, mean signed peak error, and fraction with negative peak error; when no unflagged days exist, metrics are null rather than misleading zero. Flagged calendar dates with no complete daily score are listed explicitly and are never silently dropped.

The flag set includes missing D/DF, reported imputed Demand, Adjusted Demand different from raw Demand, and gross D/DF ratio warnings. It is exploratory: not every adjusted or imputed source hour implies an incorrect observation, and "unflagged" does not certify source truth. **This does not change reported operator scores or their original source values.**

The [SRP pilot workflow](.github/workflows/c2-eia930-srp-pilot.yml) executes the sensitivity calculation **only when the selected source is EIA BALANCE bulk or the PUDL raw BALANCE archive, after both source integrity and day-coverage checks pass**. It is not run on the API route, which does not carry the original BALANCE imputed/adjusted side columns. [Seven new regression cases](tests/test_c2_eia930_flag_sensitivity.py) cover score consistency, missing flagged-day denominator, incorrect source BA, duplicate scored day, incomplete scored hour count, null empty subgroup and out-of-month flags. The new code and tests were committed to CI; **their actual CI pass is not yet verified**.

This provides a suitable precursor for joining SRP's retrospective 142 observed-high-load event days and comparing signed underforecast separately by event duration, but that event-level real-data join remains **unexecuted** without the authentic archived event CSV and current EIA source files. Source flags are not evidence of climate causality or operational original forecast-vintage validity.

### E2: frozen persistent-event versus reported operator day-ahead forecasts

The new [`scripts/c2_eia930_event_comparison.py`](scripts/c2_eia930_event_comparison.py) provides a strict **descriptive** join of an already-frozen per-day C2 event prediction table (same schema as [`c2_episode_tail_audit.py`](scripts/c2_episode_tail_audit.py)) to EIA-930 reported D/DF **complete UTC daily peaks**, keyed by **BA and ISO UTC date**. It requires explicitly selected `target`, `estimator` and `event_category`; prevents cross-model and cross-target double counting; requires an episode to have at least two consecutive dates within one year; validates the D/DF signed-error identity and the observed daily target between the two inputs (default absolute tolerance 1 MW). It refuses to score unmatched source dates, reports their **actual dates** and counts, and retains each frozen episode's **original full duration bucket**, rather than misclassifying partially matched episodes based only on the limited EIA overlap.

Daily matched records report operator, calendar and realized-weather forecast signed errors on the **same observed date**. Summary records report MAE and underforecast fraction for 2–3-day, 4–7-day and >=8-day episodes, plus (when provided) the quality-unflagged matched subset. Results are descriptive and do **not** create an operational original-vintage weather forecast.

Required inputs are **both** (a) the archived, originally fitted model-event-day predictions and (b) a verified EIA D/DF daily CSV with overlapping BA/date/peak units. Example, only after both real files have passed integrity checks:
```bash
python scripts/c2_eia930_event_comparison.py \
  /path/to/frozen_c2_episode_predictions.csv \
  /path/to/eia930_df_daily.csv \
  results/srp_operator_event_comparison \
  --ba SRP --target peak --estimator Huber \
  --event-category observed_high_demand \
  --quality-flags /path/to/raw_bulk_quality_flags.json
```
The event category argument must exactly match the archived input labels; this README example does **not** assert the label was verified in the unavailable archive. The regression suite [`tests/test_c2_eia930_event_comparison.py`](tests/test_c2_eia930_event_comparison.py) checks signed errors, missing operator days, target mismatch, episode contiguity, duplicate conditioning and source arithmetic. No real event/operator overlap has been computed in this chat, and the historical 142 SRP peak event days are **not** asserted to overlap July 2025 without evidence.

### Cross-year reuse of frozen episode identifiers (2026-11-28)

The [event/DF comparison](scripts/c2_eia930_event_comparison.py) now scopes persistent event IDs by **(test year, episode ID)**, not by ID alone. Frozen event identifiers are not guaranteed to be globally unique over 2023–2025. Previously, a perfectly valid event ID reused in two different years could falsely merge two unrelated 2-day episodes into a cross-year invalid event. A [dedicated regression case](tests/test_c2_eia930_event_comparison.py) constructs two separate 2-day episodes in 2024 and 2025 with the same ID and requires **2 episodes, 4 matched days, both in 2–3-day duration group**. This change preserves the original dates and events and does not fabricate an additional match. This is a *software change pending verified CI output*, not a new real-data operator result.

### C2 event-to-operator comparison: audit scope must not leak across years

A real inference bug in [`c2_eia930_event_comparison.py`](scripts/c2_eia930_event_comparison.py) has been corrected: a July 2025 raw BALANCE quality report covers **July 2025 only**, whereas the frozen C2 event file can contain 2023–2025 dates. Previously every matched event outside July 2025 was mistakenly counted as **quality-unflagged (clean)**, artificially inflating the sensitivity denominator.

The event join now carries a three-state flag: `true` (flagged *within audited month*), `false` (unflagged *within audited month*), and `null` (unknown: no audit coverage). A year/month must be present and valid in the raw flag report, and every source-flagged date must belong to that source month. The summary separately reports `quality_unflagged_matched`, `quality_flagged_matched`, `quality_status_unknown_matched`, and `quality_audit_scope`. **Unknown dates never enter the clean subgroup.**

The regression fixtures cover two 2024 and two 2025 matched episode dates with only July 2025 audited, requiring **one flagged, one unflagged, two unknown**; they also test source dates outside the month and missing month metadata. The three-state rule was separately checked with four local synthetic assertions; the full latest GitHub test suite remains unverified. No observed real-world event/operator matching has been performed from this correction.

### Event-input selection consistency and evidence verification (2026-11-28)

The event-to-EIA comparison's prior default `observed_high_load` conflicted with the existing C2 frozen episode-audit **test fixture**, which uses `observed_high_demand`. The [comparison script](scripts/c2_eia930_event_comparison.py) and its tests now default to `observed_high_demand`. If no selected rows exist, the error includes the **actual combinations found** in the input for the requested BA (target, estimator, event_category), making a real schema mismatch diagnosable without silently generating a new event category. The historic frozen ZIP itself was **not accessible** in this session: the default is aligned to source-controlled tests, **not** a verified assertion about labels in the 7,626-row archive; users should select the actual label shown by the file.

A local container check also re-ran the archived 2026-11-26 EIA API collector test bundle: **5/5 passed**. These are old collector unit tests, not a check of the latest GitHub repository or live workflow. No authenticated July 2025 EIA download or matched frozen-event/operator-day result has been verified in this session; the archived full event ZIP was not available from the repository or current accessible Project files. The final evidence gap remains authentic source artifacts, not the count of newly committed scripts.

### Verified authentic EIA-930 observation milestone — CISO 2024 (2026-11-28)

**Unlike earlier synthetic fixture work, this is actual recovered EIA API source data.** See [independent artifact audit and results](reports/C2_2026_11_28_CISO_2024_REAL_EIA930_DEMAND_ARTIFACT_AUDIT.md). GitHub Actions [run 44427373589](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/44427373589), successful `source-retrieval` job, had an unexpired CISO 2024 artifact (ID 14486655626). Download ZIP SHA-256 independently matched GitHub artifact metadata (`41b32b4fd15c31310871b304d455276a18468138d4458928a2910bb1929fdf9a`). Its raw and derived CSV SHA-256 also matched their acquisition manifests.

The recovered observed demand **D** has **8,784/8,784 continuous unique UTC interval-start hours and 366 complete days**. Independent computed mean hourly demand = **25,504.36 MW**; maximum hourly D = **47,571 MW** at **2024-09-06 01:00 UTC**. On a *descriptive within-2024* daily-peak nearest-rank P95 of **41,418 MW**, **19** days crossed the threshold, including **5 persistent >=2-day sequences spanning 17 days**; longest was Sept 4–10 UTC (**7 days**). This is **not** the frozen train-year event threshold or forecast evaluation, and the peak occurs on Sept 5 evening local California time.

The artifact contains **D only, no DF**. It proves EIA source acquisition and historical observed-demand completeness, **not** official day-ahead forecast accuracy, the earlier SRP 142-day event report, ERA5 geographic matching, or E3/E4 climate grid stress. The independent analysis bundle (saved separately for download in the ChatGPT turn) includes the exact Actions ZIP, original manifests, reproducible code, 366-day peaks and monthly statistics. Next real-data milestone remains obtaining **DF** with matching BA/date coverage and performing verified D/DF pairing.

### Authentic CISO 2024 threshold-sensitivity extension (2026-11-28)

An [independently executed real-data sensitivity audit](reports/C2_2026_11_28_CISO_2024_REAL_THRESHOLD_SENSITIVITY.md) extends the verified 366-day actual-demand record across five fixed, **descriptive/in-sample** nearest-rank daily peak thresholds. The P90 / P92.5 / P95 / P97.5 / P99 cutoffs are **39,279 / 39,943 / 41,418 / 43,417 / 45,112 MW**. Persistent >=2-day events total **9 / 6 / 5 / 4 / 1**, respectively, covering **35 / 23 / 17 / 10 / 3 days**. The Sept 4–10 UTC event remains a seven-day episode at P90–P95 and fragments under higher cutoffs. This is scientific **threshold sensitivity**, not predictive skill or climate-change attribution.

The downloadable source-verified audit archive includes the actual original GitHub Actions source ZIP and reproducible Python, full threshold/run CSVs and **four locally run and passing** tests; its final file SHA-256 is `75d0f8f0186d1177dff910b432dc7eab3932b9b0c303e34efc3957ae75f56874`. The repository report and user-provided analysis archive are kept distinct: the official authenticated `DF` forecast remains unavailable and no E2 operator forecast metrics are asserted.

### Authenticated CISO 2024: UTC versus Pacific DST-aware daily peak sensitivity

The latest [real-source calendar-sensitivity report](reports/C2_2026_11_28_CISO_2024_REAL_UTC_VS_PACIFIC_EVENT_SENSITIVITY.md) uses the previously independently verified 8,784 EIA demand `D` observations from [GitHub run 44427373589](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/44427373589). The Pacific calendar analysis handles the 23-hour spring-forward and 25-hour fall-back days and excludes incomplete year-boundary local dates (8 hours on Dec 31, 2023 and 16 hours on Dec 31, 2024). Thus comparison covers **366 complete UTC dates** versus **365 complete Pacific civil dates**, with a 365-date UTC common-date control.

At a full-year descriptive P95, both calendars show **5 persistent episodes and 17 episode-days**, but the seven-day September episode is **Sep 4–10 UTC** versus **Sep 3–9 Pacific**. At P97.5, the event totals change from **4 events / 10 days UTC** to **3 / 8 Pacific**. At P99, longest event duration changes from **3 days UTC** to **2 Pacific**. **350/365 same-labelled dates have different daily maxima** solely because their 24-hour windows differ.

The exact source archive, executable analysis, CSV tables, and **5/5 locally passing tests** are preserved in the downloadable `C2_CISO_2024_Timezone_Event_Sensitivity_2026-11-28.zip` (SHA-256 `afac787aa63a618040b01f837707a966efd3cb1acfe1a773268356aa093f2fa1`). **This remains descriptive observed demand D; no DF forecast skill claim.** Use UTC as the primary frozen convention for the EIA/ERA5 C2 pipeline and report BA-aware local civil-day sensitivity separately.

### E2 authentic published operator D/DF benchmark, four BA-years (2026-11-28)

The independent [BA Forecast Scorecard](https://github.com/cardinalgrid/ba-forecast-scorecard) now provides **2023–2025** actual EIA-930 D/DF aggregate scoring for CISO, SRP, AZPS and BPAT. Its [pinned-source reconciliation and baseline table](reports/C2_2026_11_28_EXTERNAL_EIA930_DF_FOUR_BA_BASELINE.md) include exact retrieved GitHub blob SHAs, its different >=20-valid-hour scoring rule, and source DOI. Published **CISO 2024** external baseline: **363 scored days, 8,711 hours, 6.97% MAPE, 73.0% negative error at the observed daily peak hour**. Our independently recovered actual CISO demand **D** source has **366 full UTC days and 8,784 hours**. These are *not the same cohort or calendar convention*, and missing DF hours cannot be inferred one-for-one from the difference. The independently published monthly September 2024 underforecast day-share is **30.0%**, but is not specific to C2's September 7-day persistence event.

This is a meaningful empirical **external reference**, **not** independently re-executed C2 operator forecast accuracy: we still must acquire and verify the original DF-hour series and synchronize it against the archived raw D. The C2 novelty priority remains event persistence, source-quality sensitivity and rigorous time/vintage boundaries, not another standalone BA scorecard.

### CISO 2024 source-vs-external-score sample reconciliation (2026-11-28)

We now have an independently executed [monthly real-D versus published-D/DF coverage reconciliation](reports/C2_2026_11_28_CISO_2024_D_VS_EXTERNAL_DF_COVERAGE_RECONCILIATION.md). It aligns the **hash-verified 8,784 original CISO 2024 observed-D UTC hours** from [run 44427373589](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/44427373589) to the **8,711 scored hours** in the independent [BA Forecast Scorecard's CISO 2024 monthly rows](data/external_reference/CISO_2024_reported_DF_monthly_BA_Scorecard_2026-11-27.csv). The full **73-hour *count difference*** occurs in **March (1 hour)** and **November (72 hours, with 3 fewer scored days)**; all other month hour totals match. [Standalone reconciliation code](scripts/c2_reconcile_ciso2024_real_d_external_df.py) is committed, with a downloadable real-data execution bundle and four passing local QA tests. These are **not identified exact missing DF timestamps** because external Data Date, >=20-valid-hour exclusion rules and historical source revisions are different from our full 24h UTC source. This is *cross-source sample reconciliation*, not yet C2-original EIA D/DF forecast validation. Next retrieve and independently check the actual original 2024 DF hourly values.

### CISO 2024 original EIA D/DF full-year source retrieval and strict scoring (2026-11-28)

A new [GitHub Actions source-to-results workflow](.github/workflows/c2-ciso-2024-eia930-df.yml) connects existing tested modules rather than inventing source numbers: `c2_fetch_eia930_df.py` collects **all 12 months of actual EIA API historical CISO D and DF** using the configured `EIA_API_KEY` secret; `c2_verify_eia930_source.py` verifies the emitted byte hash, BA/date/type and monthly API counts; `c2_eia930_day_ahead_benchmark.py` calculates observed and reported-forecast daily peaks only on **complete 24-hour UTC interval-start paired days**; `c2_eia930_coverage_scorecard.py` records coverage across **all 366 days** with absent/incomplete-day denominators. The job preserves all source rows, manifests, integrity results, scored days, exclusions and diagnostic artifacts even if network retrieval fails. A push to the workflow file initiates GitHub Actions; it can also be dispatched manually.

This is a *newly committed real-data execution attempt*, **not** evidence of a successful run. Exact job status and output are to be checked in the [workflow run list](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/workflows/c2-ciso-2024-eia930-df.yml), and no 2024 original DF skill numbers should be quoted until an actual retrieved artifact's integrity/coverage passes. It remains historical *reported* DF; API retrieval does not independently certify original issue-time forecast vintage.

### CISO 2024 independently archived observed-event × EIA DF validation bridge (2026-11-28)

The new [`c2_ciso2024_observed_event_df_check.py`](scripts/c2_ciso2024_observed_event_df_check.py) accepts **two real inputs separately**: (1) the previously SHA-verified **366-day 2024 CISO D-only daily-peak archive** and (2) the newly collected **full-year EIA reported D/DF UTC daily scoring output** (not yet verified in a successful run). It **does not** reclassify events from an incomplete DF-scored subset or silently create a forecast. Using the archived **within-2024 descriptive P95=41,418 MW** it recreates only persistent >=2-day D events, joins operator results by **BA and UTC day**, retains **all missing matched dates**, and reports the **absolute difference between the newly retrieved actual D peak and the archived D peak**. A matched day is admitted to forecast metrics only when this difference is within an explicit 1 MW source-revision tolerance.

Two different error definitions are reported *separately*: `max(DF)-max(D)` (difference of daily maxima) and `DF at the hour of the observed D peak - max(D)` (forecast at actual peak hour). This matters because the independent BA Forecast Scorecard publishes the **latter**, while the original C2 D/DF daily benchmark primarily reports the **former**. Results are shown for all matched events and for original full-episode duration groups **2–3d, 4–7d, >=8d**, each with honest **matched / source-revision-mismatched / admissible** denominators.

The [five synthetic contract tests](tests/test_c2_ciso2024_observed_event_df_check.py) are now run by the [2024 full-year D/DF workflow](.github/workflows/c2-ciso-2024-eia930-df.yml) before network collection. **No real episode-specific operator forecast result is asserted yet**: actual full-year D/DF artifacts and CI outcome still require verification, and the full-year archived D daily input must be supplied to run the post-acquisition join. In-year observed P95 is **not** a training-frozen predictive threshold, and historical reported DF has no independently certified issue-time vintage.

### Automated, hash-pinned CISO 2024 observed D × actual retrieved DF event evaluation (2026-11-28)

The [CISO 2024 full-year historical D/DF workflow](.github/workflows/c2-ciso-2024-eia930-df.yml) now includes **automatic recovery of original verified observed D from GitHub Actions run [44427373589](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/44427373589)**, artifact `c2-eia930-CISO-2024-44427373589` (artifact ID `14486655626`). It uses `actions/download-artifact@v4` with explicit cross-run ID and grants `actions: read` permissions. [Recovery script](scripts/c2_ciso2024_recover_verified_daily_d.py) **fails closed** unless the restored hourly archive's SHA-256 matches the preverified `375403e3fd278280bf8eb4140661f6dc7ab9102fa7111f2489a05c44f3051d9c`, each HE timestamp is correctly shifted by one hour, and the actual demand covers all **366 individual dates × 24 UTC hours** in 2024. A local independent recheck of the authentic source confirmed the same SHA and 8,784 valid hours.

The pipeline then invokes [observed-event × DF comparison](scripts/c2_ciso2024_observed_event_df_check.py) on this separate, frozen D-only evidence plus the newly acquired official D/DF complete-day scorecard. It computes signed underforecast at both maxima and actual-peak-hour definitions, and excludes mismatched source-revision days with explicit denominators. The archived observed-year P95=41,418 MW is only a **2024 in-sample descriptive event cutoff**; it is never represented as a training-frozen forecast threshold. In addition to the initial five event comparison fixture tests, [four recovery contract tests](tests/test_c2_ciso2024_recover_verified_daily_d.py) exercise leap-day completeness, omitted hour, invalid hour-ending stamp and wrong archive hash. These tests have been **submitted for CI, not independently confirmed to pass on GitHub**.

**Hard remaining evidence gap:** a successful 2024 full-year D/DF run, non-expired historic artifact availability (artifact recorded expiring 2026-12-19), complete source reconciliation, and actual event-condition forecast values. This workflow attempts the real analysis but no genuine DF skill results are claimed before its outputs are verified.

### CISO 2024 actual D/DF run: strict minimum paired coverage admission (2026-11-28)

The [authentic 2024 CISO DF workflow](.github/workflows/c2-ciso-2024-eia930-df.yml) now writes `ciso_2024/coverage_admission.json` and **fails closed if fewer than 350 of 366 2024 UTC calendar days contain 24 paired EIA D/DF hours**. This threshold is a predeclared **95.6% minimum full-day coverage**, not a claim that 350 good days prove forecast skill. The normal `annual_coverage.json` continues recording all complete, incomplete and absent days; GitHub `if: always()` still preserves source, failure diagnostics and full manifests if the admission fails. Event-conditional operator comparison is downstream of this gate.

**2026-11-28 local original-source recheck:** Previously recovered original CISO actual-D GitHub Actions artifact ZIP SHA-256 `41b32b4fd15c31310871b304d455276a18468138d4458928a2910bb1929fdf9a`; internal UTC-start D CSV SHA-256 `375403e3fd278280bf8eb4140661f6dc7ab9102fa7111f2489a05c44f3051d9c`; 8,784 unique hourly source rows, **366 actual complete UTC dates**, including 24 rows on Feb 29. The historical D-only source passes this check. The local runtime could not directly resolve the EIA official data domain and the current connector could not retrieve **push-triggered** Actions run records, so no claim of successfully acquired original CISO `DF` or passed fresh workflow is made; consult the [workflow run page](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/workflows/c2-ciso-2024-eia930-df.yml) for the actual execution outcome.

### E2: extreme-event-specific coverage gate (2026-11-28)

**Issue fixed:** Accepting >=350/366 *full-year* paired EIA D/DF days still permits missing/revised hours to concentrate within CISO's *actual observed extreme episodes*. Therefore a seemingly adequate annual source could produce a misleading extreme-event estimate with only fragments of the high-load episodes.

The [independently frozen 2024 CISO observed-event evaluator](scripts/c2_ciso2024_observed_event_df_check.py) now records `episode_coverage` for each original persistent episode: original start/end dates, full duration, matched 24h DF days, source-revision-mismatched days, admissible days, and a binary **complete event coverage** flag. Aggregates separately count `complete_episodes`, `partially_covered_episodes`, and `uncovered_episodes`; incomplete events are *not* relabeled as shorter events. The CLI accepts `--min-admissible-event-days` and `--min-complete-episodes`, writes the full JSON/CSV evidence **before** failing if a required minimum is missed, and continues to report two distinct signed-peak error definitions. Added [three regression tests](tests/test_c2_ciso2024_observed_event_df_check.py) for complete, partially matched, and source-revision-disqualified event cohorts.

The [2024 CISO D/DF Actions workflow](.github/workflows/c2-ciso-2024-eia930-df.yml) now requires **>=14 of the 17 archived observed-P95 persistent-event dates to be admissible, and >=4 of the 5 original episodes to be complete**, in addition to the full-year >=350/366 24h complete-day check. These are **explicit pragmatic data-admission thresholds, not scientific significance criteria**, and were chosen relative to the *already measured original D-only 5 events/17 days*, not from operator forecast results. A local independent re-read of the hash-audited 2024 daily D file reconfirmed the five fixed episodes (Jul 3–4, Jul 11–12, Jul 23–26, Aug 6–7, Sep 4–10 UTC; **2+2+4+2+7=17 days**).

The new source and regression cases are committed; **the actual push-triggered GitHub Actions outcome and real full-year CISO DF series have not been confirmed yet**. Absent source-level DF evidence, neither episode-specific MAE nor systematic operator underforecast can be claimed. The test-year **in-sample** P95 is strictly a retrospective descriptive event filter.

### First real CISO 2024 reported DF × observed high-load episode results — verified 2026-11-28

**E2 empirical milestone:** [GitHub Actions run 46214863954](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46214863954) completed **success**, including **actual EIA API 2024 D/DF source collection, source hashes, strict 24h scoring, annual admission, pinned 2024 observed-D source and episode admission**. The original [artifact ZIP](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46214863954) (ID **15291715914**) SHA-256 was independently confirmed as `bd300b907d061bda863c5e2da0b24c653eae7e4de214a656f6aab71f81379d4b`. Real API source contained **8,784 actual D** and **8,735 reported DF** hourly records (17,519 source rows). The **8,784 D hour-ending timestamps and MW values matched the earlier independent archive exactly**.

**CISO 2024:** **363/366** full UTC D/DF paired days, exclusions Nov **2–4**. Annual **daily-max MAE 690.10 MW**, mean signed daily-max error **+142.04 MW**, daily-max underforecast fraction **48.48%**; at the *actual peak hour*, underforecast fraction **69.97%**. All **5 frozen historical observed-P95 persistent high-load episodes / 17 event days** were fully paired without actual-D revisions. Events show daily-max **MAE 1,599.18 MW**, signed mean **+1,225.18 MW**, underforecast **4/17 (23.53%)**; **Sept 4–10** all **7/7 days overforecast by the daily-max definition**. July 23–26 is the contrasting event with **4/4 days underforecast**. Details, complete episode results, alternative peak-hour definition, July–Sept non-event benchmark and evidence limitations are in [the independently rechecked real DF report](reports/C2_2026_11_28_CISO_2024_FIRST_REAL_DF_EPISODE_RESULTS.md).

**Essential limits:** Historical EIA reported DF original issue-time vintage not verified, 2024 event P95 is *in-sample retrospective*, and only five episodes with no ERA5/CMIP6 controls. Event MAE is 2.48x all-year non-event daily-max MAE but only 1.32x Jul–Sep non-event MAE; do not claim causal persistence, robust multi-BA significance, or universal underforecast. This supersedes earlier statements that original hourly DF was not yet available **for CISO 2024**, but does not prove SRP/AZPS/BPAT real paired tests.

### Four-BA real EIA D/DF 2024 evidence milestone — independently rerun

**New verified 2024 source:** [SRP/AZPS/BPAT real EIA D/DF GitHub Actions run 46217893153](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46217893153) completed **success**, including all **36 BA/month EIA API totals**, source SHA integrity, 24h day scoring and all three >=350/366 admission gates. The ZIP artifact ID `15292129405` has digest `e38e2a0ea98b30f7f4da755d13b8ffb4b5dc8754bad71e7197143457172bf0a5`, revalidated byte-for-byte after download. Newly successful [full CI run 46217878952](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46217878952) confirms the `duckdb`/`pyarrow` dependency fix.

**Independently recomputed four-BA 2024 strict UTC D/DF day-max forecast MAE**: CISO **690.10 MW / 363 days**; SRP **160.86 MW / 360 days**; AZPS **156.35 MW / 366 days**; BPAT **143.72 MW / 366 days**. Daily **mean percent absolute peak error**, relative to *each day's observed peak*: **CISO 2.16%, SRP 3.03%, AZPS 2.54%, BPAT 1.88%**. Underforecast days (`max(DF)<max(D)`): **48.48%, 77.78%, 51.09%, 54.92%**, respectively. The full [real independent annual + event study](reports/C2_2026_11_28_FOUR_BA_2024_REAL_DF_AND_P95_EPISODES.md) explicitly distinguishes this max-vs-max metric from the **forecast error at the observed peak hour**.

**Full archived actual-D coverage is available only for CISO, AZPS and BPAT in the newly recovered source**, so retrospectively defined full-2024 own-BA P95 persistent high-load events (>=2 consecutive UTC days) were independently scored for **CISO 5 episodes/17 days; AZPS 5/16; BPAT 4/18**, every event day fully matched to authentic reported DF. Their event daily-max MAE was **1,599.18 / 149.31 / 214.50 MW**, versus respective non-event **645.43 / 156.67 / 140.05 MW**. **AZPS event MAE is lower** than its non-event baseline, so universal event-error-amplification is not supported. BPAT's persistent 9-day January episode also shows this need not be a summer-only phenomenon.

**Critical quality exception:** SRP's *actual D itself* has only **362 fully observed dates** (four partial D dates around March 12–17), though 360 dates have full D/DF pairing. Its own full-year observed-D P95 was **not computed** from this incomplete D file; SRP remains admitted for annual forecast scoring but quarantined from year-complete event-threshold comparisons. All P95 event definitions used here are **2024 in-sample descriptive**, not frozen prior training thresholds; EIA-reported historical DF original issuance vintage and climate/weather causal mechanisms remain unverified. A downloadable independent replication bundle preserves both original workflow ZIPs, exact source hashes and executable comparison script.

### E2 real 2023/2025 four-BA data extension and temporally frozen event threshold (2026-11-28)

The [authentic 2023/2025 four-BA EIA-930 D/DF matrix workflow](.github/workflows/c2-eia930-four-ba-2023-2025.yml) has been committed and **actually triggered** as [Actions run 46220056737](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46220056737), with parallel 2023 and 2025 jobs. Each year independently collects **all four BAs × 12 months = 48 official EIA API BA/month sources**, checks raw source SHA and 48 API month totals, scores full 24h **positive D/DF UTC** paired days, saves BA-by-BA annual errors and excluded dates, and separately applies an explicit >=350 matched-day admission. Both jobs had passed offline source tests and API-secret checks but were **still downloading official data at the time of this README update**; **no new 2023 or 2025 empirical metrics are claimed** until original successful artifacts have been downloaded and independently audited. A failed coverage gate retains the original official raw source and diagnostics.

A separate [no-leakage pilot](scripts/c2_frozen_2023_p95_evaluate_2024.py) was also committed. It derives the BA-specific nearest-rank daily-peak P95 **from 2023 observed D only**, freezes that cutoff, and applies it to **2024 observed-D days and their retrospective EIA reported DF error**. **It refuses event-threshold estimation if a single 2023 or 2024 D UTC hour is absent/nonpositive** (per BA), rather than deriving P95 from an incomplete evaluation cohort. The pilot needs verified 2023 input and is **not a completed real-data 2023→2024 result yet**. One training year is a methodological pilot; the publication design should use multi-year training thresholds, season/BA/peak-magnitude matched controls and episode-level uncertainty. Forecast vintage and causal weather impacts remain unproven.

### 2023–2025 authentic EIA reported DF: actual new evidence and source quality (2026-11-28)

**2025 successfully verified:** [four-BA matrix workflow run 46220056737](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46220056737) completed the **2025** job, original artifact `15292944067`, ZIP SHA `eb2c2515b9e2029c140759979f055f002c25a7abe33ec911a165adc46fd38822`. It passed **48 official BA/month API totals, byte-hash integrity and per-BA >=350 complete paired UTC days**. Independently recomputed daily-maximum MAE: **CISO 678.40 MW (361 days), SRP 185.98 MW (361), AZPS 295.03 MW (352), BPAT 140.84 MW (365)**. In 2024, respectively, **690.10, 160.86, 156.35, 143.72 MW**. All are real **historical *reported* DF**, not certified original issue-time vintages.

**2023 initially source-QC blocked, not unavailable:** the simultaneous 2023 EIA API acquisition succeeded and archived 69,692 records (artifact `15293615710`, CSV SHA `15bd8ca29f566de359d960ee9f3e05d991da7664213c0ffd3e7c1fa179d0ed53`), but the original source verifier treated two **negative AZPS observed D records** as fatal source-count mismatches. Independently rechecked all 48 month totals and both negative records; repaired [source verifier](scripts/c2_verify_eia930_source.py) to retain **source hashes/counts** and separately flag nonpositive quality, plus [scorer](scripts/c2_eia930_day_ahead_benchmark.py) to exclude those daily pairs. Two regression suites were updated. **The post-fix 2023 GitHub-run success is not yet certified.**

**Critical QC discovery:** SRP 2023 has **12 hours on 11 otherwise 24h-paired dates** with hourly forecast/actual outside **[0.5,2]**, including implausibly large observed values around **35,000–70,000 MW**. Its independently computed **positive-only** day-peak MAE is **1,263.77 MW on 346 days**, versus **119.19 MW on 335 days** excluding *entire* ratio-flagged days. **Do not cite 1,263.77 MW as credible operator model performance**; ratio-screened 335 days are **below the predefined 350-day annual admission** and thus descriptive QA only. This sensitivity also matters for AZPS 2024 (156.35→104.15 MW after 4 ratio-flagged days). See [full data-quality and multi-year audit report](reports/C2_2026_11_28_2023_2025_REAL_DF_QC_RERUN_AND_FROZEN_THRESHOLDS.md).

**BA-specific admission preserved:** The [2023/2025 matrix](.github/workflows/c2-eia930-four-ba-2023-2025.yml) continues enforcing >=350 strict positive-paired days **for each BA**, with any BA under threshold clearly marked **NOT ADMITTED**; it no longer discards three independently admissible BA-years when only SRP 2023 lacks sufficient coverage. Newly committed [2023 D-trained threshold → 2024 D/DF pilot](scripts/c2_frozen_2023_p95_evaluate_2024.py) avoids evaluation-year threshold leakage but intentionally rejects BAs with incomplete actual-D in either year, so *no* 2023→2024 real threshold-event result is presently claimed.

### 2023 post-fix original source validated; full 2023–2025, 12 BA-year ratio-QC audit

The **2023 job** of [run 46220439920](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46220439920) **succeeded** and its authentic ZIP **15294505301** was independently retrieved and SHA-verified (`bbcb4f280ccbf9ff1ee59b8ede39ecf6d73ecb7bbde259cd3244a2a6bcbeaf03`). **69,692 raw EIA D/DF source rows and all 48 BA-month API totals reconciled**, with 2 negative AZPS observed-D values separately reported as source-quality flags. **Three of four** 2023 BAs passed the original >=350 complete positive-pair UTC-day gate: CISO **363**, AZPS **363**, BPAT **362**; **SRP only 346, NOT ADMITTED**. The overall two-year matrix run shows failure because its **repeat 2025 download failed**, not the 2023 job; the already successful official 2025 source remains valid (artifact `15292944067`).

A new [12 BA-year 2023–2025 ratio-QC sensitivity report](reports/C2_2026_11_28_12_BA_YEAR_REAL_DF_RATIO_QC_SENSITIVITY.md) was independently recomputed from **all four SHA-pinned original Actions ZIPs**, comparing daily-maximum MAE before/after excluding entire 24h paired days with any hourly `DF/D` outside **[0.5,2]**. SRP 2023 **346 primary days, 11 ratio-flagged days / 12 hours, 335 ratio-clean days**, MAE **1,263.77→119.19 MW**; **both cohorts fail** 350-day admission and neither MAE should be cited as admitted operator performance. AZPS 2023 **153.50→107.77 MW**, AZPS 2024 **156.35→104.15 MW** after quality sensitivity; BPAT 2023–25 unaffected. The downloadable reproducibility bundle includes all four source ZIPs, **independent pure-Python code**, 12 BA-year summary, exact flagged hours and source hashes. Excluded readings are **flagged, not proven false**, and no original DF issue-time vintage or climate causality is established.

### E2 real 2024 month-reference + event-cluster bootstrap: stronger negative inference boundary

Independently reran verified **2024 real EIA D/DF** from two fixed-SHA original Github Actions archives, with full **366-day observed D** independently verified for CISO, AZPS and BPAT. The [new standalone report](reports/C2_2026_11_28_REAL_2024_MONTH_REFERENCE_EPISODE_BOOTSTRAP.md) details **14 original persistent observed-P95 episodes / 51 dates**, same-BA same-calendar-month non-event reference days and a normalized outcome `100 * abs(max(DF)-max(D)) / max(D)`. Results: event-day APE vs same-month non-event reference **CISO 3.671% vs 3.773% (day-weighted −0.102 pp)**; **AZPS 1.882% vs 2.042% (−0.160 pp)**; **BPAT 2.149% vs 1.674% (+0.476 pp)**. 

When each entire original episode is given equal weight, point estimates shift to **CISO +0.266 pp**, **AZPS +0.301 pp** and **BPAT −0.053 pp**: **each sign reverses from day weighting**, highlighting within-episode dependence. The independent **10,000-draw episode bootstrap** intervals **all span zero** (CISO −1.123 to +1.536 pp; AZPS −0.908 to +1.685; BPAT −0.933 to +0.827), and just 4–5 clusters per BA make these intervals exploratory. In the same months, event observed peaks still exceed non-event reference peaks by **+9.4 to +24.7%**, so **demand magnitude is not controlled**; no causal persistence effect, universal effect, weather attribution, or original issue-time DF claim is supported. The original hashed data ZIPs, locally executed standard-Python script, all event/control rows and 3/3 passing local regression tests are preserved in the separately delivered reproducibility archive.

### E2 retrospective demand-scale overlap check, authentic 2024 operator D/DF (2026-11-28)

A new [real-data within-BA/month unique-control peak-demand matching audit](reports/C2_2026_11_28_REAL_2024_LOAD_MATCH_COMMON_SUPPORT.md) used original source-hashed authentic 2024 CISO, AZPS, BPAT EIA D/DF and independently restored all **366 days** of observed D. Its *unchanged observed-2024 descriptive P95 original event cohort* is CISO **5 episodes/17 days**, AZPS **5/16**, BPAT **4/18**. Each event date was matched **1:1 without control reuse**, to nearest observed peak **among the same BA/month's non-event complete D/DF days**, with strict ±5%, ±10%, and ±20% peak-demand calipers. *Unmatched original event dates remain in denominators.*

**Core finding: common-support failure.** At a **10% peak caliper**, only **CISO 8/17**, **AZPS 16/16**, **BPAT 12/18** original event days have a unique same-month comparator. Only **CISO 3/5**, **AZPS 5/5**, and **BPAT 3/4** original full episodes can be evaluated without partial-day selection. At **5%**, matched day counts are **5/17, 11/16 and 9/18** respectively. The longest CISO September 7-day event matches just **1/7** days at 10% (BPAT 9-day January event matches **3/9**). Thus the persistence *conditional on peak demand* is **not identifiable without substantial extrapolation** in the current single-year, same-month unique-control cohort.

Among *selected* matched days (do not generalize to unmatched events), APE mean differences at 10% are **CISO −0.23 pp, AZPS −0.60 pp, BPAT +0.33 pp**. An exploratory **whole-original-episode**, equal-complete-episode bootstrap (10,000 draws, only full original episodes) yields **CISO −0.014 pp [−4.093,+3.727]**, **AZPS −0.135 [−1.356,+1.380]**, and **BPAT +0.073 [−1.343,+1.137]**. All interval bounds span zero with very few original episodes: do not claim equivalence or causal null findings.

The independent matching program executed on SHA-checked original artifacts, **five local regression tests passed**, and the complete matching/episode/out-of-support CSVs and original source ZIPs are preserved as a downloadable replication package. This is a retrospective **in-2024 observed P95 descriptive sensitivity**. It is not a verified issue-time forecast, temporally frozen training threshold, weekday/weather matched causal estimate, or a new GitHub Actions run. Next best advance is expanding years for common support while preserving source-QC and avoiding extrapolation.

### E2: Real cross-year global optimal matching shows unstable 2024 persistence contrasts

New [independently executed 2024 event × 2023/2024/2025 control-pool report](reports/C2_2026_11_28_REAL_CROSSYEAR_OPTIMAL_LOAD_MATCH.md) evaluates unchanged observed 2024 in-sample P95 persistent-demand events (**CISO 17 days/5 episodes, AZPS 16/5, BPAT 18/4**) against original SHA-verified EIA historical D/DF. A **global maximum-cardinality, then minimum-peak-gap 1:1 match** replaces earlier greedy assignment, with control peak **below the same BA's original 2024 descriptive P95**, same BA/calendar month, ±5%, ±10%, ±20% actual-peak calipers, no replacement, and **DF/D [0.5,2]** sensitivity QC applied to each control pool. SRP excluded from event comparisons due to incomplete observed D, and 2023 SRP was below the predeclared 350-day gate. The new algorithm passed **7/7 independent local tests**, including original ZIP SHA, no reused controls, same-month/caliper adherence and optimal assignment counterexample. It is **not** claimed to be run in GitHub CI.

At **±10%**: matched 2024-original event days for **CISO 12/17 (2024-only control), 12/17 (2023-only), 14/17 (2023+2025)**; for **AZPS 16/16 across all 3 pools**; and for **BPAT 12/18, 11/18, 13/18**. CISO's within-2024 result improves on the previous **greedy 8/17** mainly through the new optimized assignment (not simply more years). But the **matched-day standardized APE contrast reverses**: **CISO −1.403 percentage points** on 2024 controls versus **+1.187 pp** on 2023+2025 controls. Bootstrap intervals from **only 2–5 fully matched episodes** are exploratory, not publication-grade inference; no generalizable persistence causal effect is supported. **2025 as a 2024 control is retrospective and forward-looking for 2024**, so only the 2023-only policy could serve as prior-year control under any prospective design. Weather, weekday, and operator forecast-vintage differences are still unaddressed.

Complete four-original-ZIP independent reproducibility bundle, SciPy matching code, 7 regression tests and all 27 scenario summaries / pair records were prepared separately for download in this conversation.

### E2: Past-only 2023 controls and weekday-constrained optimal matching for 2024 authentic events

The independently executed [past-only weekday matching / common-support report](reports/C2_2026_11_28_REAL_PAST_ONLY_WEEKDAY_MATCHING_SUPPORT.md) reanalyzes real **2024 CISO, AZPS, BPAT EIA-reported D/DF** using **2023-only** (not future 2025) quality-screened controls. Original full-year 2024 D P95 observed episode cohorts are *unchanged* (CISO **5 episodes/17 days**, AZPS **5/16**, BPAT **4/18**). Maximum-cardinality/minimum-demand-gap 1:1 matching keeps each control unique and within BA, calendar month and peak caliper, then compares (1) no weekday restriction, (2) weekday vs weekend, (3) exact weekday. **2023 SRP is excluded** because it fails the original >=350 admissible D/DF-day gate and 2024 SRP actual D is incomplete.

At the **±10% observed peak caliper**, matched original event days fall **CISO 12/17 → 10/17 → 6/17**; **AZPS 16/16 → 14/16 → 11/16**; **BPAT 11/18 → 8/18 → 6/18** as calendar constraints increase. Fully matched original episodes fall to only **2/5 for CISO** and **1/4 for BPAT** at exact weekday. Even the sign of selected-day APE differences changes between specifications (e.g. CISO **−0.021 pp** without weekday restriction versus **+1.351 pp** exact weekday), so these are **descriptive sensitivity / empirical overlap diagnostics**, not stable persistence effects. Whole-episode intervals are not produced when fewer than two complete events exist; intervals with 2–5 are explicitly exploratory.

The independent local implementation passed **8/8 tests** for genuine source SHA, fixed original episode sizes, past-only no-replacement controls, actual caliper/weekday compliance, monotone common support and deterministic uncertainty. Full code, original Actions source ZIPs, 27 summary designs and each matched/unmatched original event-date row are included in this conversation's [reproducibility archive](reports/C2_2026_11_28_REAL_PAST_ONLY_WEEKDAY_MATCHING_SUPPORT.md); **the new analysis itself was executed locally, not in GitHub Actions**. Retrospective **2024 outcome-year P95** is still used to define events, so controls precede the event year but the *classification is not prospectively frozen*. No verified DF first-issue vintage or weather-conditional causal interpretation.

### E2 2024: Why past-only weekday+peak matching fails — structural no-candidate vs competition

A new [independently executed real-source support-failure decomposition report](reports/C2_2026_11_28_REAL_PAST_ONLY_SUPPORT_FAILURE_DECOMPOSITION.md) diagnoses each original **2024 CISO/AZPS/BPAT observed-D P95** persistent event date under **SHA-pinned authentic 2023 EIA D/DF controls** and the same 1:1 global optimal assignment. Each date is classified as (1) assigned, (2) **no qualifying comparator even allowing reuse**, or (3) at least one comparator but **insufficient distinct controls in global no-replacement assignment**. This distinguishes actual absence of source analogs from control assignment scarcity without dropping unmatched event dates.

At **±10%** actual peak tolerance, within month: **CISO 12 matched / 5 no candidate / 0 competition** (17 event dates), **AZPS 16/0/0** (16), **BPAT 11/7/0** (18). Under additional **exact weekday**: **CISO 6/7/4**, **AZPS 11/2/3**, **BPAT 6/12/0**. Thus even a better matching algorithm **cannot** recover CISO's 7 or BPAT's 12 strict-weekday event dates with *zero eligible prior-year comparator*. All 27 BA×caliper×calendar-rule scenarios were independently recomputed from three original source-hashed Actions ZIPs. The tested code and every original event-day status are delivered in a standalone reproducibility archive; **5/5 local tests passed**, but this local analysis is **not** a newly run GitHub workflow. Extreme events are still defined by retrospective in-2024 P95, historical DF issue-time vintage remains uncertified, and these overlap diagnostics are not an identified causal forecast effect.

### E2: 2023-only seasonal comparator window × weekday sensitivity (81 authentic scenarios)

The new [real-source season-window audit report](reports/C2_2026_11_29_REAL_PAST_ONLY_SEASON_WINDOW_81_SCENARIOS.md) independently recomputed **81 designs** from **SHA-verified 2023 + 2024 authentic EIA-930 D/DF** (3 BAs × 3 calendar windows × 3 weekday rules × 3 peak calipers). Events stay fixed at the original 2024 observed-D in-sample P95 persistent cohorts (**CISO 5/17 days; AZPS 5/16; BPAT 4/18**). Candidate controls use **2023 only**, complete positive D/DF UTC days, hourly DF/D sensitivity [0.5,2], and a BA-specific below-event-threshold peak; assignment maximizes matches without control reuse then minimizes peak gap. The [new GitHub CLI](scripts/c2_e2_season_window_diagnostic.py) consumes standardized, separately independently SHA-audited real event and control CSV; a [synthetic regression test suite](tests/test_c2_e2_season_window_diagnostic.py) was added.

At **10% peak caliper and exact same weekday**, 2023 control matched/original 2024 event days are: **CISO same month 6/17 → adjacent month 8/17 → quarter 10/17**; **AZPS 11/16 → 16/16 → 16/16**; **BPAT 6/18 → 12/18 → 11/18**. AZPS attains 5/5 fully matched original episodes under broader windows, but CISO remains only 2/5. BPAT adjacent-month can outperform same-quarter due to quarter boundaries. **More controls are not necessarily more valid controls**: cross-month weather and demand regimes differ. These are *common-support sensitivity* results, not inferred persistence/weather effects, and the original reported DF issue-time vintage remains unverified.

An independently executed **original-archive loader** and CSV-input CLI returned exactly the same **81 scenario match counts**; the source-run **7/7 local tests passed**. Downloadable reproducibility ZIP includes all three exact-source authentic archives, derived input CSV, both source scripts, tests, detailed 81 scenario summary and all original event-date status rows (ZIP SHA `8562d7db7d8a91feef14727b18a44ba85a8c458a2f82c46f06a2f3aef2ce590c`).

### E2: Actual ERA5 weather-proxy joined to 2024 official EIA D/DF, with E1/API source-vintage gate

A new [independently rerun actual-source hourly E1/E2 weather–forecast bridge](reports/C2_2026_11_29_REAL_E1_ERA5_TO_2024_E2_DF_SOURCE_VINTAGE_BRIDGE.md) reuses the **already verified six-year real 2020–2025 ERA5 2-m candidate-area source** ([E1 run 43629200989](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/43629200989), original archive SHA `bc226839dbd4ababedfe2b4079cb79f06c3b0dd9d9971f3c98b3d27256eaa504`) and authentic 2024 EIA API original D/DF ([CISO 46214863954](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46214863954), [other BAs 46217893153](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46217893153)). Exact original ZIP SHA and E1 inner-gzip SHA independently verified; EIA hour-ending is converted to UTC interval start, without filling missing demand/forecast hours.

**Real 2024 source-vintage reconciliation:** Each BA has **8,784 real ERA5 candidate-temperature hours**. Comparing E1 archived D to E2 API D **only where both are present** yields **CISO 0 / 8,736 differing hours**, **AZPS 0 / 8,784**, **BPAT 56 / 8,784**, and **SRP 1 / 8,736**. BPAT mismatches span 25 dates Aug–Oct 2024; do **not** silently replace official E2 API D with E1 archived D. The verified **1,455** complete 24h **API D+DF** UTC days (CISO **363**, AZPS **366**, BPAT **366**, SRP **360**) each have all 24 E1 weather-proxy hours and can form an exploratory *candidate weather* daily panel. CISO's E1 D is missing 48 API-present hours, but these do not need to suppress the E2 D/DF score cohort. SRP remains ineligible for full-year actual-D P95 because API D is missing 48 hours. The new [source bridge script](scripts/c2_e2_e1_era5_to_real_df_source_bridge.py) and [original-artifact CI workflow](.github/workflows/c2-e2-2024-era5-df-source-bridge.yml) were committed; [run 46236878162](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46236878162) was queued at the initial check. The independently executed replication bundle contains all three real archived ZIPs, local script and 1,464 BA-date output rows.

**Scientific guard:** E1 ERA5 area-weighted climate exposure uses historically **UNAPPROVED candidate BA GIS**; is not vetted load-weighted weather, and historical EIA `DF` original issue vintage is not independently attested. This join is **real-source evidence/quality audit only**, NOT proof of causal temperature impacts or an admitted weather-conditional operator skill model. Final BA geography and source-vintage admission are still pending.

### E2: real candidate ERA5 thermal common-support test with past-only 2023 D/DF controls (2026-11-29)

The [real-source temperature support audit](reports/C2_2026_11_29_REAL_ERA5_CANDIDATE_TEMPERATURE_COMMON_SUPPORT.md) joins the original **2020–2025 SHA-verified E1 candidate-area ERA5 hourly 2m reanalysis** to actual, source-verified **2023 EIA historical D/DF comparator days** and unchanged **2024 CISO 17-day / AZPS 16-day / BPAT 18-day** persistent observed-P95 event dates (51 total). First, the separate genuine hourly E1 ERA5 × 2024 API D/DF [Actions run 46236878162](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/46236878162) **completed success**, confirming all three original archive digests, **1,455 fully paired API D/DF + candidate ERA5 2024 dates**, and E1-vs-API observed-D source vintage differences (**CISO 0; AZPS 0; BPAT 56; SRP 1 hourly values**). E2 API source D/DF, never E1 archive D, remains the operator prediction score input.

Using strictly **past-only 2023 controls**, exact weekday, 10% observed peak caliper, no replacement, and ±1 calendar month, matching original 2024 event dates with **no candidate ERA5 daily-mean temperature restriction** yields **CISO 8/17, AZPS 16/16, BPAT 12/18**. Tightening temperature tolerance to **±2°C** yields **CISO 5/17 (1/5 complete episodes), AZPS 16/16 (5/5 complete episodes), BPAT 9/18 (2/4 complete episodes)**. At ±4°C: **CISO 7/17, AZPS 16/16, BPAT 12/18**. A 48-design sweep also includes same-month windows, ±6°C and daily maximum temperature. The independent local code [`scripts/c2_e2_era5_weather_common_support.py`](scripts/c2_e2_era5_weather_common_support.py) and [seven offline tests](tests/test_c2_e2_era5_weather_common_support.py) were committed; **7/7 local tests passed** and a portable second local run returned byte-identical **48-scenario summary CSV**. All 51 original event days remain in each scenario denominator.

**Hard scientific gate:** E1 temperature uses a **historically UNAPPROVED 2018-derived BA candidate-area GIS mask**, with unknown BA/time validity and no verified electricity-load spatial weighting. This is a *real ERA5 proxy* common-support and source quality exploration, **not** an admitted weather-conditional operator model or evidence of causal climate effects. The EIA historical DF original first-issue forecast vintage and independent historical peak threshold remain uncertified. Original four ZIP artifacts, executed local source, tests, 48-summary table and 816 event-date detail rows were packaged in the conversation for reproducibility.
