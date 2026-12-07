# C2 E3 archived prediction ledgers: recovery and admission guide

**Updated 2026-12-05. Data-recovery checkpoint, not fresh model evidence.**

## Scientifically verified at the present checkpoint

- The original SRP observed-weather Ridge/Huber error figure [Actions run #47587644260](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47587644260) completed successfully and generated source-provenance-locked SVG and manifest. This uses already committed retrospective aggregate CSVs, not the daily prediction ledger.
- The original four-BA retrospective crosscheck [run #47571046703](https://github.com/ys30/Climate-Grid-Stress-Prediction/actions/runs/47571046703) completed successfully with actual source summaries; 11/12 BA×target annual average groups improved with realized candidate ERA5. No new model fit.
- The 2026-11-26 source report [original 52,392-row model evaluation](C2_2026_11_26_FOUR_BA_EXTREME_EVENT_HUBER_RIDGE_ACTUAL_TEST_DAY_AUDIT.md) and [original persistent signed-error audit](C2_2026_11_26_FOUR_BA_EPISODE_DURATION_SIGNED_ERROR_NO_RETRAIN_AUDIT.md) refer to genuine, earlier completed local reproducibility bundles. The files are not on repository main or available as release assets, and a review of available GitHub Actions artifacts has not located the complete ZIP. Their contents are **not recovered** by the present change.

## Frozen original archive identities

| Original ZIP basename | Expected byte-level SHA-256 | Previously documented content |
|---|---|---|
| `C2_Four_BA_20261126_EventStratified_Ridge_Huber_RealSource_Backtest.zip` | `c2b786d98a9f63043516aedd7144aa2600e2bac1613852597b27c2d0199f2d5e` | original event-stratified Ridge/Huber reproducibility, including 52,392 model prediction rows |
| `C2_20261126_Persistent_Event_Duration_Signed_Error_Repro.zip` | `ddfd96bde7405a2ea9b28fa9df9cae4897739440614227704f0b246b34b9e0d8` | original episode-duration signed errors and 7,626 paired episode-day rows |

**Additional frozen outer bundle identified in the 2026-11-26 episode-duration audit:** `C2_20261126_Four_BA_Persistent_Event_Paired_Weekblock_Audit.zip`, historical SHA-256 `e8b38e7402eab3808b9518587e01f8ec511927176671231d8a4e051d9e93dc5f`. The original report says this bundle contained a nested event-prediction archive whose CRC had been checked in the previous execution. The local discovery and archive inventory tools now recognize this **third outer ZIP** by digest, including when renamed. Verifying the outer archive only establishes the bundle's identity and its directly contained member inventory; it does **not** authenticate a nested prediction ledger, independently establish the claimed 52,392/7,626 counts, or bypass source-schema normalization. Nested members must be separately examined and traced before the full B analysis can use them.

These SHA values are copied from the previously published empirical reports, **not computed afresh from accessible local bundles**.

## Intake of a recovered original ZIP

Use Python 3.11+ from the repository root:

```bash
python -m scripts.c2_e3_original_prediction_archive_intake \
  --archive /path/to/C2_20261126_Persistent_Event_Duration_Signed_Error_Repro.zip \
  --out results/e3_recovery/persistent_original_inventory.json
```

The CLI will fail closed if its bytes do not match **either frozen original SHA-256** (including for renamed copies), if ZIP CRC fails, if archive members use unsafe paths or repeated names, or if an included CSV is malformed. The generated inventory includes each source CSV column schema, physical file hash and row count. A 7,626- or 52,392-row CSV is a **candidate**, not automatically the correct ledger; schemas and within-estimator paired keys require independent auditing.

Do **not** use `--allow-fixture` on the CLI. This flag exists only in the Python test helper to exercise synthetic ZIP fixtures without making a real-world claim. The CI that tests archive integrity is therefore **contract-only** until an original archived file is actually supplied and successfully verified.

## After first successful original ZIP recovery

1. Inspect original source column names and row uniqueness; do not assume the newer generic `scripts/c2_e3_paired_peak_evaluation.py` input schema matches the archived ledger automatically.
2. Explicitly identify model, weather regime, BA, UTC date, target, actual demand and source flags. Verify original forecast error identity and no time or sample leakage before mapping to a standardized evaluation table.
3. Check the genuine prior 52,392-row or 7,626-pair denominator; independent episode counting uses BA and year, with same estimator, same date and same observed target.
4. Recompute signed bias, conditional underforecast share/magnitude, P95 observed-demand strata, episode duration 2–3/4–7/8+ and matched-pair delta MAE. Keep both original source-flagged and flagged-only sensitivity populations.
5. Confirm prior SRP 142-day 100% Huber underprediction **from actual original rows**, not from aggregate MAE reports; then add BA-wide figures and day/episode provenance for the manuscript.
6. No claim of independent forecast-vintage verification, operator-certified BA weather geometry, blind test, climate attribution or CMIP6/PyPSA projection is implied by a recovered CSV.

## Blockers

Historical negative-demand AZPS 2023 records and original SRP spike provenance, BA weather mask geography, truly issued and time-available weather forecasts, and an uninspected independent evaluation block remain unresolved. Recovery of the prior ZIP only resolves reproducibility of that **previously inspected** study; it does not unlock future SSP or calibrated PyPSA adequacy claims.

## December 5 continuation: independent original episode-day signed-error re-audit entry point

The `scripts/c2_e3_original_episode_day_signed_error.py` CLI now accepts an **explicitly mapped** original source prediction ledger with the following columns: `ba,utc_day,target,estimator,event,episode_id,actual_demand_mw,calendar_prediction_mw,weather_prediction_mw,source_flagged`. The `target` is explicitly one of `peak,p95,mean`; mixing targets or using 52,392 model-level predictions as if they were the 7,626 paired observations is disallowed. All original daily model predictions must be paired first and without dropping unmatched/flagged original dates without accounting for them.

```bash
python -m scripts.c2_e3_original_episode_day_signed_error \
  --csv /path/to/recovered_original_7626_normalized_pairs.csv \
  --sha256 EXACT_SHA256_OF_THIS_NORMALIZED_CSV \
  --out results/e3_recovery/original_episode_day_signed_error.json
```

The script requires exactly **7,626** rows, an independently recorded CSV hash, and checks BA/year, target, estimator, explicit source flags, unique same-target/source-day/event keys, and contiguous source-defined episodes with at least two days. It computes signed error and underforecast statistics separately by BA × target × event × estimator. It does not bootstrap or infer source authenticity merely because a CSV digest was passed.

**Important provenance distinction:** The `--sha256` argument binds *a specific normalized CSV* for reproducibility, but is not an independently registered original archive hash and does not prove that the mapping reflects the original archived model outputs. The frozen parent ZIP SHA verification, original-member SHA evidence, schema mapping review, raw denominator checks, and event-source verification must all happen before any re-computed rates are reported as empirical findings. This source ledger has **not yet been recovered** in this continuation.

## Continuation: full-episode duration-stratified scoring

The episode-day evaluator now emits `episode_duration_strata` alongside its original signed-error and leave-one-episode-out reports. The duration categories are **2–3 days**, **4–7 days**, and **8 or more days**. Duration is assigned to a complete source-defined contiguous episode (same BA, test year, target, event and estimator), not inferred from the subset of days after filtering. The output reports episode count and event-day count separately, calendar/weather MAE, paired ΔMAE, weather signed error, conditional underforecast fraction and magnitude, and number of source-flagged records.

The rows are event-day-weighted descriptive summaries of a previously inspected retrospective cohort. Neither a confidence interval nor an operational forecast is produced. Tests use only synthetic observations; the original 7,626-row paired ledger still must be restored and checked against its SHA-pinned original ZIP before any new empirical duration statistics can be claimed.

## Event-overlap denominator audit (December 5 update)

The episode-day validation now enforces identical observed load and source-anomaly status on every repeated **BA × physical UTC date × target**, regardless of whether the row is labeled as a cold, warm or high-load event, or scored by Ridge versus Huber. A conflict causes failure rather than treating it as a second independent physical observation. Source episode IDs and date contiguity are still evaluated separately within each BA × year × target × event × estimator.

The original-ledger output now also contains `cohort_denominators`, which reports (i) all model/event rows, (ii) unique BA × day × target source keys, (iii) distinct BA × day × target × event keys, (iv) independent source episode IDs stratified by BA/year/target/event, and (v) physical keys present in multiple event categories. **Do not treat 7,626 archived within-estimator pairs as 7,626 independent physical days** without this accounting. Because a single physical day can appear in different targets, event labels and estimator groups, the denominators for the manuscript must be declared with their keys.

These are checks on the recovered, normalized source ledger, not newly recovered historical observations. Tests use synthetic examples of overlapping event days and conflicting source values.

## Source-anomaly retention versus statistical admission

The earlier E3 episode auditor incorrectly rejected all observations with `actual_demand_mw <= 0`, as well as negative model predictions. That rule could silently prevent an original-source fidelity audit in the presence of known EIA-930 negative-demand spikes, which were explicitly retained in earlier real-source backtests. The revised auditor **keeps every finite** observed and predicted value, including negative/zero values, and reports `nonpositive_observed_days`, `negative_calendar_prediction_days`, `negative_weather_prediction_days`, and `source_flagged_days` separately in each relevant result table. It still rejects NaN and infinite values because the signed-error and MAE identities would become undefined.

**Source retention is not source approval.** Counts need to be interpreted alongside the original EIA-930 anomaly manifest, with flagged/unflagged and sensitivity results made visible. These source anomalies can dominate MAE and cannot be reclassified as genuine system demand or silently deleted; their downstream operational model admission remains blocked pending authoritative verification. The revised behavior was checked using synthetic tests; no original ZIP was recovered in this step.

## Model-prediction duplication across event labels

The intake also validates that `(BA, UTC date, target, estimator)` has exactly one calendar-model forecast and one weather-model forecast, even if the same day appears in cold/warm/high-load persistent event subsets. Ridge and Huber predictions may legitimately differ from each other, but the prediction of *one fixed estimator* cannot depend on which retrospective event category is used to score it. This prevents accidental event-specific row remapping from manufacturing different predictions or inflating apparent evidence. A synthetic regression test covers the conflict and verifies that Ridge and Huber retain legitimate cross-estimator differences.

## December 6 verification: exhaustive repository artifact-name inventory (recovery remains blocked)

The GitHub REST Actions artifact listing was paged across **7 pages** (100 requested per page), covering **691 artifact metadata entries** on the `ys30/Climate-Grid-Stress-Prediction` repository at the time of this check. GitHub Releases returned **no releases**. The metadata-name inventory contained no artifact explicitly named for either frozen original ZIP basename, the 52,392-row full event-stratified prediction ledger, or the 7,626-pair original duration signed-error ledger. Thus neither archive has been positively located through these endpoints; this check **does not inspect the bytes of all 691 artifacts**, and cannot exclude mislabeled or externally stored copies.

Nearby but **not substitutes** include GitHub Actions artifacts `15971795097` (E3 actual committed aggregate crosscheck; 2,769 bytes) and `15960144726` (SRP source-derived figure; 1,924 bytes), each a tiny downstream summary/figure artifact, not an authentic daily-prediction archive. E2 historical BA source material and unrelated E1/FERC material likewise cannot substitute for the model-specific E3 event-day ledger. No new date-level prediction rows were reconstructed or invented.

**Exact recovery priority**:
1. Search the original local/download directories and any prior exported ChatGPT or Codex working files for `C2_20261126_Persistent_Event_Duration_Signed_Error_Repro.zip` and `C2_Four_BA_20261126_EventStratified_Ridge_Huber_RealSource_Backtest.zip`. The original ZIPs are historically documented as local bundles, not observed available in GitHub Releases.
2. Verify raw SHA-256 against the two frozen digests above, then use `scripts/c2_e3_original_prediction_archive_intake.py` for ZIP safety, CRC, file inventory and source schema assessment.
3. Separately map the original exact calendar/weather paired predictions to the normalized 7,626-row contract. Confirm that these are within-estimator weather-vs-calendar *pairs*, not 7,626 statistically independent BA-days or 15,252 distinct observed physical events.
4. Reconcile the previously reported SRP 142 observed-high-load days and the source-flagged training-only experiment with actual per-day and per-fold records. Refrain from asserting a newly reproduced 100% signed underforecast figure until the matching original row-level ledger is retrieved and verified.

**Research status:** E3 real committed aggregate summaries can be audited and discussed; reconstructed day-level statistical inference, provenance-certified prediction skill and future grid-climate projections remain blocked by missing original ledgers and separate source/geography/forecast-vintage admission gates.

## December 6: hardened original ZIP intake before decompression

The SHA-pinned archive intake was strengthened to inspect all ZIP member metadata **before** invoking `ZipFile.testzip()`, which decompresses every member. The preflight rejects: unsafe relative/absolute and Windows drive paths, repeated names, symbolic-link members, encrypted members, more than 3,000 members, individual declared expanded sizes over 500 MB, and total declared expanded size over 750 MB. Only after these preliminary guards pass does it run CRC validation and inspect CSV schemas. Limits are safety policy thresholds, **not claims about the historical archive**. Synthetic regression fixtures cover total-size rejection, symbolic links and Windows path traversal.

The original archive's presence and SHA-256 remain unverified. An ingestion script passing synthetic safety tests does not reproduce any original signed-error, bias, weather feature or episode-duration result.

## December 6: local original ZIP recovery search (content hash, not name)

The repository now includes `scripts/c2_e3_find_frozen_prediction_archives.py` to search local directories without extracting or rewriting files. It calculates SHA-256 in streaming chunks for ZIP candidates; a *renamed* archive is still discoverable because the hash, rather than the filename, identifies either frozen original bundle. A ZIP with the historical basename but wrong bytes is clearly reported as **not verified**, never promoted. The search skips symlinks, has file-count and size limits and produces a machine-readable inventory.

Example for a machine with saved artifacts (change paths as appropriate):

```bash
python -m scripts.c2_e3_find_frozen_prediction_archives ~/Downloads ~/Documents \\
    --out results/e3_recovery/local_original_zip_search.json
```

On Windows PowerShell with Python installed, use explicit folder paths:

```powershell
python -m scripts.c2_e3_find_frozen_prediction_archives "C:\\Users\\YOUR_USER\\Downloads" "D:\\research" --out results/e3_recovery/local_original_zip_search.json
```

An exact `sha256_match=true` is necessary for original byte-level recognition, **not sufficient for date-level predictive evidence admission**. After a match, pass the archived bytes through the pinned CRC/schema inventory tool and separately reconcile the exact real prediction records. The newly added local-search workflow tests synthetic ZIP fixtures only; it does not mean either original archive has been recovered.

## December 6 intake interoperability fix: renamed original copies

The local discovery helper can identify exact historical ZIP bytes despite a backup tool changing their basename. The downstream `scripts/c2_e3_original_prediction_archive_intake.py` verifier now follows the same **content-first** rule: an arbitrary filename is acceptable **only if the actual bytes hash to one of the two pre-registered original archive SHA-256 values**. A correctly named file with changed bytes remains rejected; a caller-provided digest cannot authorize an unknown archive. The output additionally records `frozen_original_archive` as the canonical manifest name. Hashing streams in 1-MiB chunks to avoid reading full archives into memory. ZIP member names containing NUL characters are explicitly rejected.

This fixes a code-path contradiction between filename-independent discovery and name-dependent inspection. Regression tests exercise the handoff with synthetic archives by temporarily substituting *test-only* expected hashes. No real archive has been located or admitted by this code-only change.

## December 6: normalized-CSV digest is not original-source authentication

A subsequent evidence-gate audit found that the episode-day scoring CLI previously labeled its output `previously_inspected_original_daily_error_audit_only` even when the sole external proof was a user-supplied normalized CSV and its own SHA-256. This could be mistakenly read as independently verifying the earlier frozen 7,626-row original archive. The script now labels output `normalized_csv_descriptive_audit_only_unverified_source`, explicitly records `normalized_csv_sha256`, and sets `frozen_original_archive_sha256_verified=false`, `normalization_lineage_verified_against_original_archive=false`, and `independent_source_admission=false`. Automated regression tests enforce these limitations.

This is a correction of scientific **provenance wording**, not a change to MAE calculations or new empirical results. The frozen ZIP ingestion remains the separate trust gate; even valid input counts and same-estimator forecast pairing do not authenticate how the standardized CSV was mapped. The full original ZIP and original-to-normalized lineage remain necessary before treating the computed event-day diagnostics as independently reproduced historical evidence.

## December 6: correcting the within-estimator versus cross-estimator denominator

The earlier frozen empirical report explicitly describes **15,252 calendar/weather model-event records** mapped to **7,626 within-estimator calendar–weather day pairs**, grouped by BA × target × estimator × event × duration. A matched calendar-versus-realized-weather prediction from a **single estimator** is therefore a legitimate row in the 7,626-row normalized ledger. It does **not** logically require the same physical BA/day/target/event to appear under both Ridge and Huber.

Previously the scoring CLI invoked `evaluate(..., require_both_estimators=True)`, which imposed an unsupported **cross-estimator** completeness requirement on this **within-estimator** pairing cohort. The normalized CSV scorer now validates every required within-estimator calendar/weather prediction without forcing Ridge-Huber double-coverage. The denominator audit separately records `within_estimator_calendar_weather_pairs`, `event_day_keys_with_both_estimators` and `event_day_keys_with_single_estimator`. An optional stricter cross-estimator check remains available for a **separate matched Ridge-versus-Huber study**, not as a prerequisite for original-row recovery. Two synthetic tests verify these distinctions.

The number 7,626 still describes rows of previously archived model-event-day pairs, **not 7,626 independent physical dates or independent episodes**. No original frozen source ZIP was recovered by this change; the source-provenance flags remain unverified.

## December 6: independent-day denominator correction

The original 7,626 within-estimator calendar/weather pairs can repeat not just across Ridge/Huber and overlapping cold/warm/high-load labels, but also across **daily peak, P95 and mean** outcomes. The restored-ledger audit now separately reports `unique_ba_utc_calendar_days` (BA × UTC date) and `unique_ba_utc_days_in_multiple_targets`, distinct from `unique_physical_ba_day_target_keys` (BA × UTC date × target). Per-BA summaries include `unique_utc_calendar_days`. The latter target-specific key identifies distinct **outcomes**, not distinct observed BA-day units. No independence should be asserted even for unique BA calendar days because weather events can span consecutive days, neighboring BAs may share storms, and different targets may be correlated. Original source episode counts and appropriate temporal/spatial clustering must be handled separately.

Synthetic regression tests verify that two observed BA dates across 3 targets produce 6 BA-date-target keys but only **2 BA calendar days**, and that repeated estimators and events do not inflate this count. This fixes misleading denominator labeling; it does not produce new empirical daily counts until the original frozen ZIP is recovered and mapped.

## December 6: byte-preserving original-CSV extraction and provenance manifest

The repository now includes `scripts/c2_e3_extract_verified_original_member.py` as an optional second step **after finding the original frozen ZIP**. It invokes the frozen-hash, ZIP-safety, CRC and CSV inventory verifier before exporting one exact original CSV member unchanged. It writes a companion `<CSV filename>.source.json` manifest containing the canonical frozen ZIP name, archive SHA-256, original ZIP member path, source CSV SHA-256, byte count, row count, headers and output location. Neither existing CSV outputs nor existing provenance manifests are overwritten.

Example (after finding the original ZIP and identifying the member path from the inventory):

```bash
python -m scripts.c2_e3_extract_verified_original_member \\
    --archive "/path/to/renamed-or-original.zip" \\
    --member "exact/original/member.csv" \\
    --out results/e3_recovery/original_source_member.csv
```

The extracted CSV is **original member bytes**, not yet a normalized model-pair ledger. The manifest deliberately marks `original_to_normalized_schema_mapping_verified=false` and `daily_predictive_statistics_independently_recomputed=false`. This closes the practical byte-level chain-of-custody gap between a recovered ZIP and the subsequent auditable source-to-normalized field mapping. The CI uses synthetic archives and **does not establish that an original E3 ZIP has actually been found**.

## December 6: reverify exported source CSV before normalization

A correctly emitted `*.source.json` manifest alone is not a permanent guarantee: someone can edit the extracted CSV or edit its provenance manifest after export. The extraction CLI now has a read-only `--verify-export` mode, which **reopens the original frozen ZIP**, repeats its registered SHA-256 and ZIP member inventory checks, and verifies that the current CSV bytes and manifest fields match the source member. It rejects modified CSV data, altered source member identity and forged sizes/row counts. Example:

```bash
python -m scripts.c2_e3_extract_verified_original_member \\
  --archive "/path/to/frozen-or-renamed-original.zip" \\
  --verify-export results/e3_recovery/original_source_member.csv
```

This is a prerequisite for defensible schema normalization, not yet a normalized event-day dataset or new empirical result. The command still cannot recover an original ZIP that is absent and continues to state `original_to_normalized_schema_mapping_verified=false`. Synthetic regression tests cover changed exported bytes and altered manifests.

## December 7: safely inventorying the nested original archive

The third SHA-pinned original `C2_20261126_Four_BA_Persistent_Event_Paired_Weekblock_Audit.zip` may hold a nested prediction ZIP. After a physical copy is located, authenticate the **outer** original by running the frozen archive intake; it must match the registered `e8b38e7402eab3808b9518587e01f8ec511927176671231d8a4e051d9e93dc5f` digest. Use the outer inventory's exact inner ZIP member path, not a guessed basename.

```bash
python -m scripts.c2_e3_original_prediction_archive_intake \\
  --archive /path/to/recovered_outer_bundle.zip \\
  --out results/e3_recovery/outer_original_inventory.json

python -m scripts.c2_e3_inventory_frozen_nested_archive \\
  --archive /path/to/recovered_outer_bundle.zip \\
  --member 'ACTUAL/INNER_MEMBER_PATH.zip' \\
  --out results/e3_recovery/inner_original_inventory.json
```

The second command validates the frozen parent ZIP, restricts nested decompression size, rejects unsafe or duplicate nested members and encrypted/symlink members, checks inner CRC and inventories nested CSVs with their row counts and SHA-256. It **does not extract any nested member to disk**, does not recursively trust additional nested layers, and cannot by itself attest to model training, the claimed 52,392 original model rows or 7,626 paired episode-day rows. A matching count identifies only a possible CSV candidate, not a certified prediction ledger. Any source-to-normalized mapping and later signed-error calculations require a separate documented, byte-preserving lineage chain.

Until a real frozen ZIP is found, the CI for this code verifies **synthetic safety contracts only**; no empirical source recovery is claimed. If the outer ZIP remains unavailable, these commands cannot reproduce historical data. The third frozen SHA expands the search scope rather than solving the data gap.

## December 7: byte-preserving nested CSV export and re-verification

After a **real frozen outer ZIP** is located and `scripts.c2_e3_inventory_frozen_nested_archive` identifies a CSV inside its nested ZIP, export that exact member *without normalizing rows*:

```bash
python -m scripts.c2_e3_extract_verified_nested_csv \\
  --archive /path/to/verified_outer_original.zip \\
  --inner-member 'ACTUAL/INNER_MEMBER_PATH.zip' \\
  --csv-member 'ACTUAL/INNER_CSV_MEMBER.csv' \\
  --out results/e3_recovery/nested_original_source.csv

python -m scripts.c2_e3_extract_verified_nested_csv \\
  --archive /path/to/verified_outer_original.zip \\
  --verify-export results/e3_recovery/nested_original_source.csv
```

The program repeats parent frozen-SHA checks, nested ZIP member safety/CRC and nested CSV digest validation, writes unchanged source CSV bytes and creates `.nested-source.json` with the parent archive name/hash, nested ZIP path/hash, original CSV path/hash/row count and explicit **unverified normalized mapping / unverified model outcomes** declarations. Re-verification repeats the comparison against the actual frozen-parent bytes and rejects modified source CSV or manifest; matching filename, row count or a standalone checksum is not sufficient. No original ZIP has been supplied to this CI, so tests only use synthetic archives.

**Remaining hard bridge:** inspect authentic extracted CSV columns, produce a reviewed source-to-normalized 7,626-pair mapping preserving observed values, flags and model identities, reconcile complete source-row denominators, and only then run episode signed-bias, same-date Ridge/Huber, LOEO and LOYO routines. Do not promote an extract to an empirical prediction ledger simply because its candidate row count matches.

## December 7: source-row-preserving normalized original paired-ledger mapping

After the **frozen original ZIP was actually located**, an original CSV was extracted and its source manifest was reverified against that ZIP (either direct-member `.source.json` or nested-member `.nested-source.json`), the next action is to **inspect the original column headers** and create a manually reviewed mapping. The mapping file must have JSON keys `mapping_version`, `reviewed_one_row_per_within_estimator_pair` (boolean `true` only after original schema review), and `source_columns`, an exact 10-key normalized-column-to-original-column dictionary. No source column may be reused to manufacture two different required fields. The original source CSV must already contain **7,626 within-estimator, weather/calendar paired event-day rows**. This module does not pivot, join or guess pairs from a 52,392-row per-model prediction ledger.

```bash
python -m scripts.c2_e3_map_verified_original_pairs \\
  --archive /path/to/actual_frozen_original.zip \\
  --source-csv results/e3_recovery/extracted_original.csv \\
  --mapping /path/to/reviewed_original_column_map.json \\
  --out results/e3_recovery/normalized_verified_7626_pairs.csv
```

Before writing data, the program re-verifies the original parent ZIP hash, exported original CSV and companion original-source manifest, checks exact expected row count, requires complete one-to-one column mapping, and applies the existing strict normalized validator (episode contiguity, source-observed consistency, signed-error finiteness, original flags, and source-duplicated predictions). It writes an unchanged-row-order normalized CSV plus `.lineage.json` containing archive, original source, mapping and normalized digests; it drops **zero rows**. **Test fixtures mock original-archive verification; CI does not prove these historical records were recovered or mapped.**

After the real source has passed this gate, supply the normalized CSV's new SHA-256 as the `--sha256` argument to `scripts.c2_e3_original_episode_day_signed_error` and `scripts.c2_e3_b_matched_estimator_contrasts`. This mapping procedure is deliberately limited to the already paired ledger; **if source prediction rows must first be joined or pivoted, no reconstruction claim is authorized and a separately reviewed source-level pairing procedure is needed**.

The original experiment remains a previously inspected, realized-weather retrospective comparison, not a blind operational test or a prospective PyPSA adequacy forecast.
