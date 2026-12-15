#!/usr/bin/env python3
"""Original CEC vs original HIFLD CISO polygon vertex-lineage fingerprints.

Independent source acquisition, with no polygon repair for fingerprint counts.
Shared vertices may indicate a common vector lineage but are NOT provenance
proof. This script never authorizes ERA5 weighting or historical training.
"""
from __future__ import annotations
import argparse,hashlib,json,collections
from pathlib import Path
from scripts.c2_e3_b2_independent_cec_caliso_source_contrast import CEC_LAYER,HIFLD_SHA,http_json

def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for chunk in iter(lambda:f.read(1048576),b""):h.update(chunk)
    return h.hexdigest()

def coords(shape):
    """Extract exterior/interior ring coordinates without any topology repair."""
    if shape.geom_type=="Polygon":
        yield from shape.exterior.coords
        for interior in shape.interiors:
            yield from interior.coords
    elif shape.geom_type=="MultiPolygon":
        for poly in shape.geoms:yield from coords(poly)
    elif shape.geom_type=="GeometryCollection":
        for item in shape.geoms:yield from coords(item)
    else:raise ValueError("Unexpected input geometry "+shape.geom_type)

def keypoints(g,rounding):
    return set((round(x,rounding),round(y,rounding)) for x,y,*_ in coords(g))

def compare(hifld_zip,outdir):
    import geopandas as gpd
    from shapely.geometry import shape as polygon
    from shapely.validation import explain_validity
    from shapely.ops import unary_union
    if sha(hifld_zip)!=HIFLD_SHA:raise ValueError("HIFLD source SHA mismatch")
    frame=gpd.read_file("zip://"+str(Path(hifld_zip).resolve())).to_crs("EPSG:4326")
    hits=frame[frame.ID.astype(str).str.strip()=="2775"]
    if len(hits)!=1 or "CALIFORNIA INDEPENDENT SYSTEM OPERATOR" not in str(hits.iloc[0].NAME).upper():
        raise ValueError("HIFLD actual CISO numerical crosswalk unverified")
    hf=hits.iloc[0].geometry
    metadata,rawmeta,_=http_json(CEC_LAYER,{"f":"json"})
    payload,rawgeo,url=http_json(CEC_LAYER+"/query",{"where":"NAME='CALISO'","outFields":"*","returnGeometry":"true","outSR":"4326","f":"geojson"})
    features=payload.get("features",[])
    if len(features)!=2 or any(f.get("properties",{}).get("NAME")!="CALISO" for f in features):
        raise ValueError("Unexpected original CEC source feature count or identities")
    components=[polygon(f["geometry"]) for f in features]
    outdir=Path(outdir)
    outdir.mkdir(parents=True,exist_ok=True)
    for dest,raw in ((outdir/"CEC_QUERY_ORIGINAL.json",rawgeo),(outdir/"CEC_LAYER_METADATA_ORIGINAL.json",rawmeta)):
        if dest.exists():raise FileExistsError("Refuse overwrite of exact CEC source")
        dest.write_bytes(raw)
    comp=[]
    for c,f in zip(components,features):
        comp.append({"object_id":f["properties"].get("OBJECTID"),"valid":bool(c.is_valid),
                     "validity_reason":explain_validity(c),
                     "raw_coordinate_vertices_with_repeats":sum(1 for _ in coords(c)),
                     "bounds":list(c.bounds)})
    fingerprints={}
    for digits in (3,4,5,6,7,8):
        ah=keypoints(hf,digits)
        csets=[keypoints(g,digits) for g in components]
        ac=set().union(*csets)
        shared=ah & ac
        fingerprints[str(digits)]={
            "HIFLD_unique_vertices":len(ah),
            "CEC_unique_vertices":len(ac),
            "exact_shared_rounded_vertices":len(shared),
            "HIFLD_vertex_overlap_fraction":round(len(shared)/len(ah),8) if ah else None,
            "CEC_vertex_overlap_fraction":round(len(shared)/len(ac),8) if ac else None,
            "jaccard_of_rounded_vertex_sets":round(len(shared)/len(ah|ac),8) if ah|ac else None,
            "per_CEC_component_shared_counts":[len(ah & c) for c in csets]}
    report={"status":"CEC_HIFLD_ORIGINAL_VERTEX_FINGERPRINT_ONLY",
        "HIFLD_original_sha256":HIFLD_SHA,
        "CEC_query_original_sha256":hashlib.sha256(rawgeo).hexdigest(),
        "CEC_metadata_original_sha256":hashlib.sha256(rawmeta).hexdigest(),
        "CEC_query_url":url,
        "HIFLD_original_valid":bool(hf.is_valid),
        "HIFLD_original_validity_reason":explain_validity(hf),
        "HIFLD_original_bounds":list(hf.bounds),
        "CEC_components":comp,
        "fingerprint_rounded_decimal_places":fingerprints,
        "original_cartographic_lineage_confirmed":False,
        "HIFLD_CEC_independence_confirmed":False,
        "historical_BA_boundary_admitted":False,
        "ERA5_exposure_authorized":False,
        "E3_B2_model_training_authorized":False}
    return report

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--hifld-zip",required=True)
    p.add_argument("--outdir",required=True)
    a=p.parse_args()
    root=Path(a.outdir)
    result=compare(a.hifld_zip,root)
    dest=root/"CEC_HIFLD_ORIGINAL_VERTEX_FINGERPRINT_NOT_ADMITTED.json"
    if dest.exists():raise FileExistsError("No evidence overwrite")
    dest.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))

if __name__=="__main__":main()
