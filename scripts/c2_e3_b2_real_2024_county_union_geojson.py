#!/usr/bin/env python3
"""Build 2024 candidate BA county-union geometries from authentic Census boundaries.

Explicitly exploratory: EIA861 county membership does NOT identify BA-owned
territory inside a county. Overlaps are retained, never assigned to one BA.
No historical BA polygon/exposure approval or scientific model admission.
"""
import argparse,csv,hashlib,io,json,urllib.request,zipfile
from collections import Counter,defaultdict
from pathlib import Path

CENSUS_URL="https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_county_500k.zip"
BAS=("AZPS","BPAT","CISO","SRP")

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def build(source_dir,out):
    source_dir=Path(source_dir)
    out=Path(out)
    if out.exists():raise FileExistsError("Refuse overwriting source geography evidence")
    out.mkdir(parents=True)
    csvpath=source_dir/"PUDL_EIA861_2024_BA_COUNTY_CANDIDATE_ONLY.csv"
    manifest=json.loads((source_dir/"SOURCE_AUDIT.json").read_text())
    if (manifest.get("status")!="REAL_PUDL_EIA861_ANNUAL_BA_COUNTY_SOURCE_CANDIDATE_NOT_GEOMETRY"
        or manifest.get("year")!=2024 or manifest.get("candidate_csv_sha256")!=sha(csvpath)
        or manifest.get("model_training_authorized") is not False):
        raise ValueError("Original real PUDL source failed provenance/hash requirement")
    with csvpath.open(newline="",encoding="utf-8-sig") as f:
        records=list(csv.DictReader(f))
    keys=defaultdict(set)
    for r in records:
        ba=r["ba_eia930_code_candidate"]
        fips=r["county_id_fips"].zfill(5)
        if ba not in BAS or len(fips)!=5 or not fips.isdigit():
            raise ValueError("Invalid source BA/FIPS")
        if fips in keys[ba]:raise ValueError("Duplicate source county BA membership")
        keys[ba].add(fips)
    if set(keys)!=set(BAS) or sum(map(len,keys.values()))!=185:
        raise ValueError("BA source county inventory no longer matches validated 2024 probe")
    overlaps=Counter(fips for ba in BAS for fips in keys[ba])
    if sorted(fips for fips,n in overlaps.items() if n>1)!=["04007","04013","04021"]:
        raise ValueError("Observed cross-BA county membership mismatch")
    request=urllib.request.Request(CENSUS_URL,headers={"User-Agent":"C2-E3-B2-research-geography-2024/1.0"})
    with urllib.request.urlopen(request,timeout=120) as response:
        raw=response.read()
    src=out/"ORIGINAL_CENSUS_2024_CB_500k_COUNTIES.zip"
    src.write_bytes(raw)
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names=z.namelist()
        if not any(n.endswith(".shp") for n in names) or not any(n.endswith(".dbf") for n in names):
            raise ValueError("Official county geographic source archive missing geometry/database")
    import geopandas as gpd
    from shapely.ops import unary_union
    counties=gpd.read_file("zip://"+str(src.resolve()))
    required={"GEOID","geometry"}
    if not required.issubset(counties.columns) or counties.crs is None:
        raise ValueError("Official Census county GEOID/CRS missing")
    counties=counties.to_crs("EPSG:4326")
    census={str(row.GEOID):row.geometry for row in counties.itertuples()}
    needed=set().union(*keys.values())
    absent=sorted(needed-set(census))
    if absent:raise ValueError("Census geometry missing original candidate county FIPS: "+repr(absent))
    features=[]
    metrics={}
    all_geometry={}
    for ba in BAS:
        parts=[]
        for fips in sorted(keys[ba]):
            geom=census[fips]
            if geom is None or geom.is_empty or not geom.is_valid:
                raise ValueError("Invalid real original Census county geometry "+fips)
            parts.append(geom)
        union=unary_union(parts)
        if not union.is_valid or union.is_empty:raise ValueError("Candidate BA county-union invalid")
        all_geometry[ba]=union
        from shapely.geometry import mapping
        features.append({"type":"Feature",
                         "properties":{"ba":ba,"source_year":2024,
                                       "source_type":"EIA861_INFERRED_COUNTY_COVERAGE_NOT_BA_BOUNDARY",
                                       "county_membership_count":len(keys[ba]),
                                       "historical_geometry_approved":False},
                         "geometry":mapping(union)})
        metrics[ba]={"candidate_counties":len(keys[ba]),"geometry_type":union.geom_type}
    from pyproj import Transformer
    from shapely.ops import transform
    toarea=Transformer.from_crs("EPSG:4326","EPSG:5070",always_xy=True).transform
    projected={ba:transform(toarea,geom) for ba,geom in all_geometry.items()}
    pair=[]
    for i,ba in enumerate(BAS):
        for other in BAS[i+1:]:
            a=projected[ba];b=projected[other]
            area=a.intersection(b).area
            pair.append({"ba_a":ba,"ba_b":other,
                         "intersection_area_km2":area/1e6,
                         "intersection_to_union_fraction":area/(a.area+b.area-area) if a.area+b.area>area else 0})
    output=out/"PUDL_EIA861_CENSUS_2024_FOUR_BA_COUNTY_UNIONS_UNAPPROVED.geojson"
    output.write_text(json.dumps({"type":"FeatureCollection","features":features},separators=(",",":"))+"\n")
    audit={
      "status":"REAL_COUNTY_UNION_CANDIDATE_GEOMETRY_NOT_HISTORIC_BA_BOUNDARY",
      "source_year":2024,"BA_codes":list(BAS),
      "PUDL_source_retrieval_snapshot_date_UTC":manifest["retrieval_timestamp_UTC"],
      "PUDL_source_csv_sha256":sha(csvpath),
      "Census_TIGER_CB_2024_original_source_url":CENSUS_URL,
      "Census_2024_zip_sha256":sha(src),
      "candidate_geometry_geojson_sha256":sha(output),
      "county_membership_records":sum(map(len,keys.values())),
      "unique_counties":len(needed),
      "county_FIPS_multi_BA_memberships":[k for k,n in sorted(overlaps.items()) if n>1],
      "geometry_counties_by_BA":metrics,
      "candidate_pairwise_geometric_overlap":pair,
      "Census_geometry_vintage":2024,
      "EIA861_county_memberships_are_not_real_BA_control_boundaries":True,
      "county_interior_shared_BA_not_partitioned":True,
      "HIFLD_reference_compared":False,
      "independent_historical_BA_geography_approval":False,
      "ERA5_spatial_weights_built":False,
      "model_training_authorized":False
    }
    (out/"CANDIDATE_GEOGRAPHY_AUDIT.json").write_text(json.dumps(audit,indent=2)+"\n")
    print(json.dumps(audit,indent=2))
    return audit

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source-dir",required=True)
    p.add_argument("--out",required=True)
    a=p.parse_args()
    build(a.source_dir,a.out)
if __name__=="__main__":main()
