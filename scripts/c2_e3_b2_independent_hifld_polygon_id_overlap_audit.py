#!/usr/bin/env python3
"""Evidence-only HIFLD polygon identity, topology and overlap audit for C2 E3 B2.

Original PASDA Control Areas ZIP must be supplied; no geometry is admitted to
weather-exposure modeling. IDs are cross-checked against verified PUDL EIA861
BA numerical IDs, not chosen by arbitrary city anchor points.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path

BA_IDS={"AZPS":"803","BPAT":"1738","CISO":"2775","SRP":"16572"}
BA_NAMES={"AZPS":"ARIZONA PUBLIC SERVICE","BPAT":"BONNEVILLE POWER",
          "CISO":"CALIFORNIA INDEPENDENT SYSTEM OPERATOR","SRP":"SALT RIVER PROJECT"}

def audit(zip_path):
    import geopandas as gpd
    from shapely.ops import transform, unary_union
    from shapely.validation import explain_validity
    from shapely import make_valid
    from pyproj import Transformer
    path=Path(zip_path)
    original=path.read_bytes()
    frame=gpd.read_file("zip://"+str(path.resolve()))
    if frame.crs is None or "ID" not in frame or "NAME" not in frame:
        raise ValueError("Missing source CRS, ID or NAME")
    original_crs=str(frame.crs)
    frame=frame.to_crs("EPSG:4326")
    report={"status":"INDEPENDENT_HIFLD_SOURCE_GEOMETRY_AUDIT_NOT_MODEL_ADMISSION",
            "source_sha256":hashlib.sha256(original).hexdigest(),
            "source_crs":original_crs,"source_feature_count":len(frame),
            "id_crosswalk":{},"overlap":{},
            "hifld_2020_2025_historical_validity_approved":False,
            "HIFLD_PUDL_IoU_calculated":False,
            "ERA5_weights_authorized":False,
            "B2_model_training_authorized":False}
    geometries={}
    report["invalid_source_geometries"]={}
    report["exploratory_repair_sensitivity"]={}
    transformer=Transformer.from_crs("EPSG:4326","EPSG:5070",always_xy=True).transform
    for ba,code in BA_IDS.items():
        hits=frame[frame["ID"].astype(str).str.strip()==code]
        if len(hits)!=1:
            raise ValueError(f"{ba}: expected exactly one HIFLD ID {code}, found {len(hits)}")
        row=hits.iloc[0]
        name=str(row["NAME"]).upper()
        if BA_NAMES[ba] not in name:
            raise ValueError(f"{ba}: HIFLD ID matches but name contradicts PUDL: {name}")
        geo=row.geometry
        if geo is None or geo.is_empty:
            report["invalid_source_geometries"][ba]={"reason":"null or empty"}
            continue
        source_valid=bool(geo.is_valid)
        if not source_valid:
            report["invalid_source_geometries"][ba]={"reason":explain_validity(geo),"geometry_type":geo.geom_type}
        g5070=transform(transformer,geo)
        if not source_valid:
            fixed=make_valid(geo)
            poly=[g for g in getattr(fixed,"geoms",[fixed]) if g.geom_type in ("Polygon","MultiPolygon")]
            fixed_poly=unary_union(poly) if poly else None
            if fixed_poly is not None and not fixed_poly.is_empty:
                fixed_metric=transform(transformer,fixed_poly)
                report["exploratory_repair_sensitivity"][ba]={
                    "method":"shapely.make_valid; diagnostic only",
                    "repaired_geometry_type":fixed.geom_type,
                    "raw_area_km2":round(g5070.area/1e6,4),
                    "repaired_area_km2":round(fixed_metric.area/1e6,4),
                    "delta_km2":round((fixed_metric.area-g5070.area)/1e6,4)}
        if source_valid:
            geometries[ba]=g5070
        report["id_crosswalk"][ba]={"pudl_numeric_id":int(code),"hifld_id":str(row["ID"]),
            "hifld_name":name,"source_date":str(row.get("SOURCEDATE","")),
            "validation_date":str(row.get("VAL_DATE","")),
            "reported_year":str(row.get("YEAR","")),
            "valid_geometry":source_valid,"area_km2":round(g5070.area/1e6,4)}
    codes=list(BA_IDS)
    for i,a in enumerate(codes):
        for b in codes[i+1:]:
            if a not in geometries or b not in geometries:
                report["overlap"][a+"__"+b]={"status":"BLOCKED_INVALID_SOURCE_GEOMETRY"}
                continue
            ga,gb=geometries[a],geometries[b]
            inter=ga.intersection(gb).area
            union=ga.union(gb).area
            report["overlap"][a+"__"+b]={
                "intersection_km2":round(inter/1e6,4),
                "iou":round(inter/union,8) if union else None,
                "fraction_of_"+a:round(inter/ga.area,8),
                "fraction_of_"+b:round(inter/gb.area,8)}
    report["status"]=("SOURCE_INVALID_GEOMETRIES_RECORDED_MODEL_BLOCKED"
        if report["invalid_source_geometries"] else
        "FOUR_PUDL_ID_MAPPED_HIFLD_POLYGONS_AUDITED_NOT_HISTORICALLY_ADMITTED")
    return report

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--zip",required=True)
    ap.add_argument("--out",required=True)
    args=ap.parse_args()
    out=Path(args.out)
    if out.exists():raise FileExistsError("Refusing to overwrite polygon evidence")
    result=audit(args.zip)
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))

if __name__=="__main__":main()
