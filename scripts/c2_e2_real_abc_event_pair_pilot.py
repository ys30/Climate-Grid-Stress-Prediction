"""Six true public ARCO ERA5 days: original E2 2024 event / 2023 control spatial A/B/C pilot.

Pre-specified three real E2 matched days (CISO, AZPS, BPAT). Dates and
pairings are frozen from a prior real 2023-only matching analysis. Never
invent or fill weather data. Only a geographic-proxy sensitivity pilot,
NOT an all-events analysis, geographic approval or causal test.
"""
import argparse,csv,hashlib,json,statistics
from pathlib import Path
from src.c2_era5_24h_exploratory import calculate_24
from src.c2_era5_full_grid_one_hour import load_exploratory_weights
from src.c2_era5_public_probe import STORE
from src.c2_era5_AB_sevenday_sensitivity import A_SHA,B_SHA
C_SHA="741d9e1b1101b6a018311803dee6e42fda8b5dacf26ccf40e876171383335361"
PAIRS=(
    ("CISO","2024-07-03","2023-07-19"),
    ("AZPS","2024-07-06","2023-08-05"),
    ("BPAT","2024-01-11","2023-01-19"),
)
BAS=("AZPS","BPAT","CISO","SRP")
def assert_weights(paths):
    frozen=(A_SHA,B_SHA,C_SHA)
    for tag,path,expected in zip("ABC",paths,frozen):
        got=hashlib.sha256(Path(path).read_bytes()).hexdigest()
        if got!=expected:raise ValueError(f"{tag} spatial weights source SHA mismatch")
    return dict(zip("ABC",frozen))

def source_daily(fetch_day):
    """fetch_day(ISO date) returns raw real 24h A/B/C rows and source metadata."""
    records=[];manifest=[]
    for day in sorted({d for _,event,control in PAIRS for d in (event,control)}):
        rows,meta=fetch_day(day)
        if meta.get("contiguous_UTC_hours_verified") is not True or meta.get("row_count")!=288:
            raise ValueError("ERA5 one-day 24h×12 proxy/BA source coverage gate failed")
        from datetime import datetime,timedelta,timezone
        expected={datetime.fromisoformat(day+"T00:00:00+00:00")+timedelta(hours=h)
                  for h in range(24)}
        daily={}
        for row in rows:
            tag,sep,ba=row["ba"].partition("_")
            if tag not in "ABC" or not sep or ba not in BAS:
                raise ValueError("unexpected spatial treatment or BA")
            if row.get("historical_weather_exposure_approved") is not False:
                raise ValueError("expected unapproved geographical provenance")
            stamp=datetime.fromisoformat(row["timestamp_utc_start"].replace("Z","+00:00"))
            if stamp.tzinfo is None or stamp.utcoffset()!=timedelta(0) or stamp not in expected:
                raise ValueError("ERA5 UTC timestamp outside exact source day")
            k=(tag,ba)
            if stamp in daily.setdefault(k,{}):
                raise ValueError("duplicate ERA5 UTC timestamp")
            daily[k][stamp]=float(row["weighted_temperature_celsius"])
        if len(daily)!=12 or any(set(vals)!=expected for vals in daily.values()):
            raise ValueError("missing ERA5 exact UTC hours or BA/proxy observations")
        for (tag,ba),by_hour in sorted(daily.items()):
            temps=[by_hour[stamp] for stamp in sorted(expected)]
            records.append({"ba":ba,"date_utc":day,"spatial_proxy":tag,
                            "temperature_mean_c":round(statistics.mean(temps),6),
                            "temperature_max_c":round(max(temps),6),
                            "observed_hour_count":24,"historical_BA_geo_approved":False})
        manifest.append({"day":day,"source_grid_cells_per_hour":meta["source_grid_cells_per_hour"],
                         "real_era5":True,"historical_BA_geo_approved":False})
    return records,manifest

def compare_pairs(records):
    indexed={(r["ba"],r["date_utc"],r["spatial_proxy"]):r for r in records}
    results=[]
    for ba,event,control in PAIRS:
        gaps={}
        for tag in "ABC":
            t_event=indexed[(ba,event,tag)]["temperature_mean_c"]
            t_control=indexed[(ba,control,tag)]["temperature_mean_c"]
            gaps[tag]=round(abs(t_event-t_control),6)
        results.append({"ba":ba,"event_2024_utc":event,"control_2023_utc":control,
                        **{f"{tag}_candidate_tmean_gap_c":gaps[tag] for tag in "ABC"},
                        **{f"{tag}_within_4c":gaps[tag]<=4. for tag in "ABC"},
                        "proxy_method_changes_4c_decision":len({x<=4 for x in gaps.values()})>1,
                        "historical_geography_approved":False})
    return results

def save_csv(path,rows):
    with Path(path).open("w",newline="") as out:
        writer=csv.DictWriter(out,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

def run(a,b,c,manifest_path,output):
    digests=assert_weights((a,b,c))
    source=json.loads(Path(manifest_path).read_text())
    if (source.get("weight_csv_sha256")!=C_SHA
        or source.get("model_training_permitted") is not False
        or source.get("actual_customers_or_load_distribution_observed") is not False):
        raise ValueError("Census C original provenance not admitted")
    import xarray as xr
    groups={}
    for tag,path in zip("ABC",(a,b,c)):
        block=load_exploratory_weights(path)
        groups.update({f"{tag}_{ba}":cells for ba,cells in block.items()})
    ds=xr.open_zarr(STORE,chunks=None,storage_options={"token":"anon"})
    def get(day):
        return calculate_24(ds,groups,day+"T00:00:00Z")
    records,manifest=source_daily(get)
    pairs=compare_pairs(records)
    output=Path(output)
    if output.exists():raise ValueError("cannot overwrite output")
    output.mkdir(parents=True)
    save_csv(output/"six_dates_all_four_ba_abc_tmean.csv",records)
    save_csv(output/"three_frozen_real_e2_pairs_spatial_tmean_comparison.csv",pairs)
    (output/"pilot_provenance.json").write_text(json.dumps({
        "era5_source":STORE,"original_weights_sha256":digests,
        "requested_dates":[x["day"] for x in manifest],"source_real_grid_provenance":manifest,
        "frozen_original_e2_pairs":PAIRS,"original_date_selection":"previous independently verified 2023 past-only exact weekday ±10% peak and ±4C candidate A mean matching",
        "geography_approved":False,"load_weighted":False,"model_training_permitted":False,
        "not_full_historical_cohort":True,
        "claims_excluded":["causal weather impact","approved BA boundaries","2024 forecast first-issue vintage","full cohort"]
    },indent=2)+"\n")
    print(json.dumps({"pilot_pair_comparisons":pairs,"source_days":len(manifest),"weather_rows":len(records)},indent=2))
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--a-hifld",required=True)
    p.add_argument("--b-county",required=True)
    p.add_argument("--c-population",required=True)
    p.add_argument("--c-manifest",required=True)
    p.add_argument("--out",required=True)
    args=p.parse_args()
    run(args.a_hifld,args.b_county,args.c_population,args.c_manifest,args.out)
if __name__=="__main__":main()
