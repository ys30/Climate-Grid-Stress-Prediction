# C2 E2 — EIA-930 hour-ending UTC vs BA-local reporting-day verification gate

**Status:** Source-code audit and synthetic conversion tests prepared. **NOT YET a measured correction to the frozen 2023/2024 cohort**.

## Official external documentary evidence

- [EIA: About the Hourly Electric Grid Monitor](https://www.eia.gov/electricity/930-content/about.html) documents BA reporting time zones, **hour-ending** reporting, and 23-/25-hour daylight-saving-transition local days, along with revisions to data. A published API history does **not automatically prove** first-issued forecast vintage.
- [EIA-930 Form Instructions](https://omb.report/icr/202112-1905-001/doc/117324000) specify reporting UTC timestamps corresponding to the BA's own local hours.
- [PUDL EIA-930 data description](https://docs.catalyst.coop/pudl/en/v2026.4.0/data_sources/eia930.html) explains why UTC timestamps are frequently retained and why reporting time zones should not be inferred simply from the physical geography of a BA.

## Audited exact repository source behavior

1. `scripts/c2_e2_era5_weather_common_support.py`, function `read_weather`, constructs weather day keys as `(ba, t.date())`, where `t` parses `timestamp_utc_start`, then requires **24 UTC hours with hour keys 0–23**. This is a **UTC calendar day exposure**, not a verified BA-local operating-day exposure.
2. `scripts/c2_e2_spatial_proxy_matching_robustness.py`, function `cohort`, parses `date_utc` as a date and requires source-locked BA/date keys. The `matching` function imported from the common-support module enforces **weekday** and **same/adjacent calendar-month** rules on this date. No reporting-zone conversion is applied at this stage.
3. Thus, the existing 51-event/14-episode main Table 1 and 2023 control matching are valid **within the explicitly declared UTC-day scenario** only. The code as written does not establish the same 51-event coverage or the same nine effect estimates under BA-local reporting day boundaries.
4. The temperature source uses `timestamp_utc_start` (start-of-hour semantics) while EIA records are **hour-ending**. Consistent UTC-to-local day pairing of both weather and load first requires a crosswalk between their interval timestamps, followed by a deliberate local-day aggregate. It is not safe to shift dates without an hour-ending/hour-start convention and a confirmed BA zone.

## New audit implementation and limits

`scripts/c2_e2_eia930_utc_reporting_day_audit.py` explicitly accepts UTC **hour-ending** timestamps plus a user-supplied file mapping each BA to a verified **IANA reporting zone**. It checks duplicate timestamps, whether UTC calendar date/weekday/month differ from local counterparts, and groups observed timestamps into candidate local days.

It deliberately refuses:
- A missing BA zone or an ambiguous acronym such as `PST`, `MST` or `UTC`.
- Time-zone-naive or non-UTC source timestamps.
- Contradictory `source_date_utc` labels or duplicate BA/hour-ending records.
- Silent declaration that grouped local days are complete (the local-day file marks completeness **unverified** even if the count looks like 23/24/25).

Synthetic contracts cover a July local-day boundary (UTC date July 1 vs BA-local June 30) and the 2024 US March (23-hour) and November (25-hour) DST transitions. Those zones are **only synthetic test configurations**, not certified reporting-zone declarations for actual CISO/AZPS/BPAT operational source years.

## How to run on actual retrieved hourly records

First establish **the explicit historical BA reporting-zone mapping** from authoritative EIA/BA information for the year analyzed, and verify that the source timestamps truly use hour-ending UTC semantics. Prepare a JSON file:

```json
{"CISO":"<verified IANA zone>","AZPS":"<verified IANA zone>","BPAT":"<verified IANA zone>"}
```

Replace the placeholders with confirmed zones; do **not** use this JSON as-is. Input a CSV with headers `ba,timestamp_utc` and optional `source_date_utc` and execute:

```bash
python -m scripts.c2_e2_eia930_utc_reporting_day_audit \
  --hours <actual_hourly_EIA930_csv> \
  --reporting-zones <historically_verified_zone_mapping.json> \
  --timestamp-semantics hour_ending_utc \
  --out results/e2_hour_ending_local_day_audit
```

This audit must run on **actual** source-hour records before any measured mismatch rates can be published. Its output does **not** reaggregate load/DF APE or ERA5 weather to BA-local days; that would require complete, time-aligned source intervals, actual local-hour quality checks and fresh event/control eligibility qualification.

## Scientific interpretation

The potential mismatch is a genuine design vulnerability but **not yet evidence** that any of the previously reported 51 original event dates, matched-day counts, or APE contrasts will change. Publishing updated numerical estimates or claiming complete source-timezone reconciliation without the genuine BA reporting metadata and actual hourly source replay would be inappropriate.

**Next gates:** establish authority-approved BA reporting zones, obtain verified as-published versus latest EIA D/DF vintage metadata if available, perform hour-start-to-hour-end ERA5 pairing, reconstruct local-day load/APE and weather, and re-run the frozen event matching under a newly versioned local-day scenario. Never silently replace the original UTC-day baseline.
