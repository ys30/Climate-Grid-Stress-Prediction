#!/usr/bin/env python3
"""Compare real PASDA HIFLD polygons with authenticated PUDL+Census county-union candidates.

Research-only, source-specific and temporal-vintage-limited spatial diagnostics.
Invalid original HIFLD shapes are NOT silently repaired: report both raw-invalid
and exploratory make_valid-only outcomes. All model admission flags stay false.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path

BA_IDS={"AZPS":"803","BPAT":"1738","CISO":"2775","SRP":"16572"}
EXPECTED_NAMES={"AZPS":"ARIZONA PUBLIC SERVICE","BPAT":"BONNEVILLE POWER",
                "CISO":"CALIFORNIA INDEPENDENT SYSTEM OPERATOR","SRP":"SALT RIVER PROJECT"}

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def evaluate(hifld_zip,county_geojson,county_audit):
    import geopandas as gpd
    from shapely import make_valid
    from shapely.ops import transform,unary_union
    from shapely.validation import explain_validity
    from pyproj import Transformer
    original=json.loads(Path(county_audit).read_text())
    if original.get("candidate_geometry_geojson_sha256")!=digest(county_geojson):
        raise ValueError("2024 county union original SHA mismatch")
    if original.get("source_year")!=2024 or original.get("model_training_authorized") is not False:
        raise ValueError("Invalid candidate year or unsafe admission flag")
    hf=gpd.read_file("zip://"+str(Path(hifld_zip).resolve()))
    cg=gpd.read_file(county_geojson)
    if hf.crs is None or cg.crs is None:
        raise ValueError("Original geometry CRS missing")
    if not {"ID","NAME","geometry"}.issubset(hf.columns):
        raise ValueError("Original HIFLD identifiers missing")
    if "ba" not in cg.columns:
        raise ValueError("Original candidate BA labels absent")
    t=Transformer.from_crs("EPSG:4326","EPSG:5070",always_xy=True).transform
    hf=hf.to_crs("EPSG:4326")
    cg=cg.to_crs("EPSG:4326")
    result={"status":"SOURCE_CANDIDATE_GEOGRAPHY_CONTRAST_NOT_MODEL_ADMISSION",
            "original_hifld_zip_sha256":digest(hifld_zip),
            "original_county_geojson_sha256":digest(county_geojson),
            "candidate_source_audit_sha256":digest(county_audit),
            "source_scope":"HIFLD reference approx 2020/2022 vs 2024 PUDL+Census inferred county footprints",
            "comparison":{},"HIFLD_repairs_approved":False,
            "year_specific_BA_boundaries_verified":False,
            "model_use_historical_BA_geometry_approved":False,
            "ERA5_weights_authorized":False,"B2_model_training_authorized":False}
    if len(cg)!=4 or set(cg["ba"])!=set(BA_IDS):
        raise ValueError("Exactly four independently labelled candidate BA geometries required")
    for ba,number in BA_IDS.items():
        hits=hf[hf["ID"].astype(str).str.strip()==number]
        if len(hits)!=1 or EXPECTED_NAMES[ba] not in str(hits.iloc[0]["NAME"]).upper():
            raise ValueError(f"Unverified original HIFLD numeric ID/name for {ba}")
        geom=hits.iloc[0].geometry
        cand=cg[cg["ba"]==ba].iloc[0].geometry
        if geom is None or geom.is_empty or cand is None or cand.is_empty or not cand.is_valid:
            raise ValueError(f"Missing original shape or invalid candidate {ba}")
        raw_valid=bool(geom.is_valid)
        fixed=geom if raw_valid else make_valid(geom)
        # Isolate polygonal components only; discarded linework must be audited separately.
        parts=[g for g in getattr(fixed,"geoms",[fixed])
               if g.geom_type in ("Polygon","MultiPolygon")]
        if not parts:
            raise ValueError(f"No polygonal repair for {ba}")
        repaired=unary_union(parts)
        if repaired.is_empty or not repaired.is_valid:
            raise ValueError(f"Exploratory repaired shape invalid for {ba}")
        a=transform(t,repaired)
        b=transform(t,cand)
        inter=a.intersection(b).area
        union=a.union(b).area
        result["comparison"][ba]={
            "hifld_original_valid":raw_valid,
            "hifld_validity_reason":"Valid Geometry" if raw_valid else explain_validity(geom),
            "repair_method":"none" if raw_valid else "make_valid polygonal components exploratory ONLY",
            "hifld_source_date":str(hits.iloc[0].get("SOURCEDATE","")),
            "hifld_reported_year":str(hits.iloc[0].get("YEAR","")),
            "hifld_diagnostic_polygon_area_km2":round(a.area/1e6,3),
            "2024_pudl_census_county_candidate_area_km2":round(b.area/1e6,3),
            "intersection_area_km2":round(inter/1e6,3),
            "union_area_km2":round(union/1e6,3),
            "source_contrast_iou":round(inter/union,8) if union else None,
            "candidate_area_inside_hifld_fraction":round(inter/b.area,8),
            "hifld_area_inside_candidate_fraction":round(inter/a.area,8),
            "NOT_approved_as_operational_BA_boundary":True}
    return result

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--hifld-zip",required=True)
    ap.add_argument("--county-geojson",required=True)
    ap.add_argument("--county-audit",required=True)
    ap.add_argument("--out",required=True)
    args=ap.parse_args()
    dst=Path(args.out)
    if dst.exists():raise FileExistsError("No overwrite of published source comparison")
    result=evaluate(args.hifld_zip,args.county_geojson,args.county_audit)
    dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))

if __name__=="__main__":main()
