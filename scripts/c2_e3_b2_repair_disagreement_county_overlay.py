#!/usr/bin/env python3
"""County-intersection forensic audit of C2 HIFLD repair disagreement.

All operations use verified original spatial bytes. The census county is an
intersection index, NOT proof of BA membership or correct polygon repair.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path

BA_IDS={"BPAT":("1738","BONNEVILLE POWER"),"CISO":("2775","CALIFORNIA INDEPENDENT SYSTEM OPERATOR")}
HIFLD_SHA="426dafdddbc86b73a7aed9ba3c51f66d3598021b289aa9e0ccf4784eb897a088"
COUNTIES_SHA="da4051717caec55c75e3748c3608c2a3dbde8d1ff401bbaf4f952e3c3fb63ef1"
COUNTY_CANDIDATE_SHA="81e42abc8d701e79643dad11d3b842d46d23526c0a4137a30135fe587a9e774c"

def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as file:
        for chunk in iter(lambda:file.read(1048576),b""):
            h.update(chunk)
    return h.hexdigest()

def get_polygon(g):
    from shapely.ops import unary_union
    if g.is_empty:raise ValueError("Empty repaired polygon")
    pieces=[]
    def walk(x):
        if x.geom_type in ("Polygon","MultiPolygon"):
            pieces.append(x)
        else:
            for z in getattr(x,"geoms",[]):walk(z)
    walk(g)
    if not pieces:raise ValueError("No polygonal repaired elements")
    return unary_union(pieces)

def analyze(hifld_zip,census_zip,county_candidate):
    import geopandas as gpd
    from shapely import make_valid
    from shapely.ops import transform
    from pyproj import Transformer
    if (sha(hifld_zip),sha(census_zip),sha(county_candidate)) != (HIFLD_SHA,COUNTIES_SHA,COUNTY_CANDIDATE_SHA):
        raise ValueError("Source SHA mismatch; no substitution permitted")
    hf=gpd.read_file("zip://"+str(Path(hifld_zip).resolve())).to_crs("EPSG:5070")
    county=gpd.read_file("zip://"+str(Path(census_zip).resolve())).to_crs("EPSG:5070")
    candidate=gpd.read_file(county_candidate).to_crs("EPSG:5070")
    if not {"ID","NAME"}.issubset(hf.columns) or not {"GEOID","NAME","STATEFP"}.issubset(county.columns):
        raise ValueError("Original source identity columns absent")
    if len(candidate)!=4 or set(candidate.ba)!=set(("AZPS","BPAT","CISO","SRP")):
        raise ValueError("County-union candidate mismatched")
    if len(set(county.GEOID))!=len(county):
        raise ValueError("Original Census county IDs duplicated")
    from shapely.strtree import STRtree
    geoms=list(county.geometry)
    idx=STRtree(geoms)
    out={"status":"REPAIR_DISAGREEMENT_COUNTY_FOOTPRINT_FORENSIC_ONLY",
         "original_hifld_zip_sha256":HIFLD_SHA,
         "original_census_zip_sha256":COUNTIES_SHA,
         "original_candidate_geojson_sha256":COUNTY_CANDIDATE_SHA,
         "source_interpretation":"2020 HIFLD repair differences intersecting 2024 Census counties; NOT proof of BA operational area",
         "ba_diagnostics":{},
         "historical_geography_approved":False,
         "repair_algorithm_approved":False,
         "ERA5_exposure_authorized":False,
         "E3_B2_model_training_authorized":False}
    for ba,(code,name) in BA_IDS.items():
        hits=hf[hf.ID.astype(str).str.strip()==code]
        if len(hits)!=1 or name not in str(hits.iloc[0].NAME).upper():
            raise ValueError("BA identity cannot be independently verified: "+ba)
        raw=hits.iloc[0].geometry
        if raw.is_valid:
            raise ValueError("Expected original invalid geometry for "+ba)
        a=get_polygon(make_valid(raw))
        b=get_polygon(raw.buffer(0))
        if not (a.is_valid and b.is_valid):raise ValueError("Failed to obtain valid diagnostic polygons")
        buffer_only=b.difference(a)
        valid_only=a.difference(b)
        if not (buffer_only.is_valid and valid_only.is_valid):
            raise ValueError("Invalid repair difference")
        signed=buffer_only.area-valid_only.area
        discrepancy=buffer_only.symmetric_difference(valid_only)
        candidate_geom=candidate[candidate.ba==ba].iloc[0].geometry
        if not candidate_geom.is_valid:raise ValueError("Invalid county candidate")
        matches=[]
        for index in idx.query(discrepancy,predicate="intersects"):
            k=int(index)
            g=geoms[k]
            intersection=g.intersection(discrepancy).area
            if intersection<=1:continue
            matches.append({"county_fips":str(county.iloc[k].GEOID),
                "county_name":str(county.iloc[k].NAME),
                "state_fips":str(county.iloc[k].STATEFP),
                "repair_disagreement_intersection_km2":round(intersection/1e6,6),
                "fraction_of_county_area":round(intersection/g.area,9),
                "fraction_of_total_repair_disagreement":round(intersection/discrepancy.area,9)})
        matches.sort(key=lambda r:(-r["repair_disagreement_intersection_km2"],r["county_fips"]))
        total=sum(v["repair_disagreement_intersection_km2"] for v in matches)
        result={"repair_disagreement_area_km2":round(discrepancy.area/1e6,6),
            "make_valid_only_area_km2":round(valid_only.area/1e6,6),
            "buffer_zero_only_area_km2":round(buffer_only.area/1e6,6),
            "net_area_difference_km2":round(signed/1e6,6),
            "counties_intersected":len(matches),"intersected_area_sum_km2":round(total,6),
            "area_reconciliation_gap_km2":round(discrepancy.area/1e6-total,6),
            "intersection_of_disagreement_with_2024_BA_candidate_km2":round(discrepancy.intersection(candidate_geom).area/1e6,6),
            "county_hits":matches,"historical_BA_membership_proven":False}
        # Census counties form a nationwide partition: allow only modest coastal/geometry residual.
        if abs(result["area_reconciliation_gap_km2"])>max(5.0,0.03*result["repair_disagreement_area_km2"]):
            raise ValueError("Census coverage reconciliation failed for "+ba)
        out["ba_diagnostics"][ba]=result
    return out

def main():
    p=argparse.ArgumentParser()
    for arg in ("hifld-zip","census-zip","county-candidate","out"):
        p.add_argument("--"+arg,required=True)
    x=p.parse_args()
    dst=Path(x.out)
    if dst.exists():raise FileExistsError("No overwrite of evidence")
    report=analyze(x.hifld_zip,x.census_zip,x.county_candidate)
    dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({**{k:v for k,v in report.items() if k!="ba_diagnostics"},
        "ba_diagnostics":{k:{**{q:r for q,r in v.items() if q!="county_hits"},
                                  "top_county_hits":v["county_hits"][:12]} for k,v in report["ba_diagnostics"].items()}},indent=2))

if __name__=="__main__":
    main()
