#!/usr/bin/env python3
"""E2 gate: audit UTC-hour grouping vs explicitly supplied BA reporting zones.

NO inferred BA timezone. Reported-zone configuration is required and must be
verified from the primary EIA reporting metadata by the investigator. A supplied
ISO UTC timestamp represents the instant of a source hour-ending observation
only when --timestamp-semantics=hour_ending_utc is declared. Never silently
convert UTC dates into BA-local reporting dates or overwrite original cohorts.

Input CSV columns: ba,timestamp_utc[,source_date_utc].
`source_date_utc` is a date label to audit; it is NOT evidence of issue time.
Only a complete, consecutive source period supports interpreting local-day
hour counts, otherwise treat 23/24/25 counts as provisional.
"""
import argparse,csv,datetime as dt,json,hashlib
from collections import defaultdict,Counter
from pathlib import Path
from zoneinfo import ZoneInfo,ZoneInfoNotFoundError

BAS=("CISO","AZPS","BPAT")
UTC=dt.timezone.utc

def zone_config(path):
    cfg=json.loads(Path(path).read_text(encoding="utf-8"))
    if set(cfg)!=set(BAS):raise ValueError("explicit reporting zone required for all three BAs")
    out={}
    for ba,z in cfg.items():
        if not isinstance(z,str) or not z or z.upper() in ("UTC","ET","PT","MT","PST","MST","PDT","MDT"):
            raise ValueError("require explicit IANA reporting zone, not guessed abbreviation or UTC")
        try:out[ba]=ZoneInfo(z)
        except ZoneInfoNotFoundError as exc:raise ValueError(f"unknown IANA zone for {ba}") from exc
    return out

def parse_utc(value):
    raw=value.strip()
    if raw.endswith("Z"):raw=raw[:-1]+"+00:00"
    stamp=dt.datetime.fromisoformat(raw)
    if stamp.tzinfo is None or stamp.utcoffset()!=dt.timedelta(0):
        raise ValueError("UTC hour-ending source requires an offset-aware UTC timestamp")
    return stamp.astimezone(UTC)

def audit(rows,zones):
    seen=set();result=[];by_day=defaultdict(list);original=Counter()
    for row in rows:
        ba=row["ba"]
        if ba not in zones:raise ValueError("unknown BA")
        utc_end=parse_utc(row["timestamp_utc"])
        key=ba,utc_end
        if key in seen:raise ValueError("duplicate BA UTC hour ending")
        seen.add(key)
        local=utc_end.astimezone(zones[ba])
        # Assign each hour-ending observation to the local operating day of
        # the preceding one-hour interval, never the instantaneous end day.
        # Subtract in UTC before zone conversion to avoid DST-fold arithmetic.
        interval_midpoint=(utc_end-dt.timedelta(minutes=30)).astimezone(zones[ba])
        operating_day=interval_midpoint.date()
        reported=row.get("source_date_utc","").strip()
        if reported and reported!=utc_end.date().isoformat():
            raise ValueError("source_date_utc contradicts timestamp_utc")
        difference=operating_day!=utc_end.date()
        original[ba]+=1
        by_day[(ba,operating_day)].append(utc_end)
        result.append({"ba":ba,"timestamp_utc":utc_end.isoformat(),
            "utc_date":utc_end.date().isoformat(),
            "reporting_zone":zones[ba].key,
            "local_date":operating_day.isoformat(),
            "local_hour_ending":local.isoformat(),
            "local_instant_calendar_date":local.date().isoformat(),
            "hour_ending_operating_day_rule":"INTERVAL_MIDPOINT",
            "local_utc_calendar_date_differs":str(difference),
            "local_weekday_differs":str(operating_day.weekday()!=utc_end.weekday()),
            "local_month_differs":str(operating_day.month!=utc_end.month)})
    result.sort(key=lambda r:(r["ba"],r["timestamp_utc"]))
    dayrows=[]
    for (ba,day),timestamps in sorted(by_day.items()):
        unique=sorted(timestamps)
        consecutive=all(b-a==dt.timedelta(hours=1) for a,b in zip(unique,unique[1:]))
        dayrows.append({"ba":ba,"local_date":day.isoformat(),
            "reporting_zone":zones[ba].key,"observed_hour_ending_timestamps":len(unique),
            "consecutive_utc_hours_within_observed_local_day":str(consecutive),
            "complete_local_day_verified":"False",
            "dst_23_25_hour_interpretation":"REQUIRES_COMPLETE_HOURLY_COVERAGE"})
    summary=[]
    for ba in BAS:
        subset=[r for r in result if r["ba"]==ba]
        summary.append({"ba":ba,"reporting_zone":zones[ba].key,"utc_hour_ending_rows":len(subset),
            "utc_vs_local_date_mismatches":sum(r["local_utc_calendar_date_differs"]=="True" for r in subset),
            "utc_vs_local_weekday_mismatches":sum(r["local_weekday_differs"]=="True" for r in subset),
            "utc_vs_local_month_mismatches":sum(r["local_month_differs"]=="True" for r in subset),
            "zone_validated_against_source_metadata":"False",
            "local_day_cohort_recomputed":"False",
            "forecast_first_issue_vintage_verified":"False"})
    return result,dayrows,summary

def write_csv(path,rows):
    with Path(path).open("w",newline="",encoding="utf-8") as f:
        if not rows:raise ValueError("no rows to write")
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--hours",required=True)
    p.add_argument("--reporting-zones",required=True)
    p.add_argument("--timestamp-semantics",choices=["hour_ending_utc"],required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    target=Path(a.out)
    if target.exists():p.error("refuse overwriting prior audit")
    zones=zone_config(a.reporting_zones)
    with Path(a.hours).open(newline="",encoding="utf-8-sig") as f:
        reader=csv.DictReader(f)
        if not {"ba","timestamp_utc"}.issubset(reader.fieldnames or []):
            raise ValueError("required ba,timestamp_utc fields")
        rows=list(reader)
    if not rows:raise ValueError("no source hourly rows")
    hourly,daily,summary=audit(rows,zones)
    target.mkdir(parents=True)
    write_csv(target/"utc_vs_reporting_local_hourly.csv",hourly)
    write_csv(target/"reporting_local_day_coverage_UNVERIFIED.csv",daily)
    write_csv(target/"utc_vs_reporting_local_summary.csv",summary)
    metadata={"status":"DATE_CONVENTION_AUDIT_NOT_VALIDATED_BA_OPERATIONAL_DAYS",
        "source_hour_csv_sha256":hashlib.sha256(Path(a.hours).read_bytes()).hexdigest(),
        "explicit_zone_json_sha256":hashlib.sha256(Path(a.reporting_zones).read_bytes()).hexdigest(),
        "timestamp_semantics":a.timestamp_semantics,
        "zones_verified_from_BA_reporting_metadata":False,
        "complete_hourly_coverage_verified":False,
        "local_day_event_cohort_rebuilt":False,
        "local_day_ERA5_exposure_reaggregated":False,
        "original_EIA_DF_first_issue_verified":False,
        "date_mismatch_means_causal_effect":False}
    (target/"scientific_admission.json").write_text(json.dumps(metadata,indent=2,sort_keys=True)+"\n")
    print(json.dumps(summary,indent=2))

if __name__=="__main__":main()
