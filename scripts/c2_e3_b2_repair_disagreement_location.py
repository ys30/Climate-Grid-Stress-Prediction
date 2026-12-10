#!/usr/bin/env python3
"""C2 E3 B2: spatially locate repair disagreement and county/HIFLD mismatches.

Exploratory source diagnostics, not approved historical BA service territory.
Require authentic source SHA; no model-facing outputs or approved repairs.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path

ORIGINAL_HIFLD_SHA = "426dafdddbc86b73a7aed9ba3c51f66d3598021b289aa9e0ccf4784eb897a088"
COUNTY_GEOJSON_SHA = "81e42abc8d701e79643dad11d3b842d46d23526c0a4137a30135fe587a9e774c"
BA_IDS = {"AZPS": ("803", "ARIZONA PUBLIC SERVICE"), "BPAT": ("1738", "BONNEVILLE POWER"),
          "CISO": ("2775", "CALIFORNIA INDEPENDENT SYSTEM OPERATOR"),
          "SRP": ("16572", "SALT RIVER PROJECT")}


def hash_file(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as file:
        for chunk in iter(lambda:file.read(2**20),b""):
            h.update(chunk)
    return h.hexdigest()


def polygon_parts(geometry):
    from shapely.ops import unary_union
    if geometry is None or geometry.is_empty:
        raise ValueError("No polygonal repair")
    if geometry.geom_type in ("Polygon","MultiPolygon"):
        return geometry
    parts=[]
    for g in getattr(geometry,"geoms",[]):
        if g.geom_type in ("Polygon","MultiPolygon"):
            parts.append(g)
        elif hasattr(g,"geoms"):
            try:
                parts.append(polygon_parts(g))
            except ValueError:
                pass
    if not parts:
        raise ValueError("Repair contains no polygonal pieces")
    return unary_union(parts)


def largest_components(geometry, n=8):
    """Top unequal areas; diagnostic centroid is not an authoritative BA location."""
    shapes=list(getattr(geometry,"geoms",[geometry]))
    polygons=[g for g in shapes if g.geom_type=="Polygon" and not g.is_empty]
    polygons.sort(key=lambda g:g.area,reverse=True)
    return [{"area_km2":round(p.area/1e6,4),
             "representative_point_lon_lat":None} for p in polygons[:n]]


def run(hifld_zip, county_geojson, county_audit):
    import geopandas as gpd
    from pyproj import Transformer
    from shapely import make_valid
    from shapely.ops import transform
    from shapely.validation import explain_validity
    if hash_file(hifld_zip)!=ORIGINAL_HIFLD_SHA or hash_file(county_geojson)!=COUNTY_GEOJSON_SHA:
        raise ValueError("Original-source SHA changed; independent re-review required")
    metadata=json.loads(Path(county_audit).read_text())
    if metadata.get("candidate_geometry_geojson_sha256")!=COUNTY_GEOJSON_SHA or metadata.get("source_year")!=2024 or metadata.get("model_training_authorized") is not False:
        raise ValueError("2024 county candidate source audit mismatch")
    a=gpd.read_file("zip://"+str(Path(hifld_zip).resolve()))
    b=gpd.read_file(county_geojson)
    if a.crs is None or b.crs is None or len(b)!=4 or set(b["ba"])!=set(BA_IDS):
        raise ValueError("Missing CRS or exact four-BA candidates")
    proj=Transformer.from_crs("EPSG:4326","EPSG:5070",always_xy=True).transform
    back=Transformer.from_crs("EPSG:5070","EPSG:4326",always_xy=True).transform
    a=a.to_crs("EPSG:4326")
    b=b.to_crs("EPSG:4326")
    report={"status":"HIFLD_REPAIR_DISAGREEMENT_SPATIAL_DIAGNOSTIC_NOT_MODEL_ADMISSION",
        "original_hifld_sha256":ORIGINAL_HIFLD_SHA,
        "county_candidate_geojson_sha256":COUNTY_GEOJSON_SHA,
        "observed_results":{},
        "historical_BA_boundary_approved":False,
        "HIFLD_repair_admitted":False,
        "ERA5_spatial_exposure_authorized":False,
        "E3_B2_model_training_authorized":False}
    for ba,(identity,name) in BA_IDS.items():
        hits=a[a["ID"].astype(str).str.strip()==identity]
        if len(hits)!=1 or name not in str(hits.iloc[0]["NAME"]).upper():
            raise ValueError("HIFLD organization crosswalk failed: "+ba)
        raw=hits.iloc[0].geometry
        if raw is None or raw.is_empty:raise ValueError("Empty original geometry: "+ba)
        county=b[b["ba"]==ba].iloc[0].geometry
        if county is None or county.is_empty or not county.is_valid:
            raise ValueError("Invalid county candidate: "+ba)
        valid=bool(raw.is_valid)
        mv=transform(proj,polygon_parts(make_valid(raw)))
        bz=transform(proj,polygon_parts(raw.buffer(0)))
        c=transform(proj,county)
        if not mv.is_valid or not bz.is_valid or not c.is_valid:
            raise ValueError("Invalid diagnostic geometry: "+ba)
        d=mv.symmetric_difference(bz)
        mv_only=mv.difference(bz)
        bz_only=bz.difference(mv)
        county_overhang=c.difference(mv)
        hifld_outside=mv.difference(c)
        def metrics(g):
            polys=polygon_parts(g) if not g.is_empty else None
            if polys is None:return {"area_km2":0.0,"largest_components":[]}
            elements=list(polys.geoms) if polys.geom_type=="MultiPolygon" else [polys]
            elements.sort(key=lambda z:z.area,reverse=True)
            items=[]
            for el in elements[:8]:
                p=transform(back,el.representative_point())
                items.append({"area_km2":round(el.area/1e6,4),
                              "representative_point_lon":round(p.x,5),
                              "representative_point_lat":round(p.y,5)})
            return {"area_km2":round(g.area/1e6,4),
                    "polygon_component_count":len(elements),
                    "top_eight_components":items,
                    "top_eight_area_fraction":round(sum(z.area for z in elements[:8])/g.area,7)}
        report["observed_results"][ba]={
          "original_source_valid":valid,
          "original_invalid_reason":None if valid else explain_validity(raw),
          "make_valid_exclusive":metrics(mv_only),
          "buffer_zero_exclusive":metrics(bz_only),
          "method_symmetric_difference":metrics(d),
          "county_candidate_outside_make_valid":metrics(county_overhang),
          "make_valid_outside_county_candidate":metrics(hifld_outside),
          "repair_method_approval":False,
          "cross_vintage_boundary_change_claim":False}
    return report


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--hifld-zip",required=True)
    p.add_argument("--county-geojson",required=True)
    p.add_argument("--county-audit",required=True)
    p.add_argument("--out",required=True)
    args=p.parse_args()
    dest=Path(args.out)
    if dest.exists():raise FileExistsError("Never overwrite evidence")
    dest.parent.mkdir(parents=True,exist_ok=True)
    result=run(args.hifld_zip,args.county_geojson,args.county_audit)
    dest.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))


if __name__=="__main__":main()
