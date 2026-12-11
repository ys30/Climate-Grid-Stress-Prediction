#!/usr/bin/env python3
"""Independent California Energy Commission CALISO polygon contrast (research-only).

The official CEC ArcGIS FeatureServer layer reports a 2021-08-03 data edit date;
this is an independent GIS source, not an approved year-specific operational BA
geometry. Never use result as historical E3 model weights.
"""
from __future__ import annotations
import argparse,hashlib,json,urllib.parse,urllib.request
from pathlib import Path

HIFLD_SHA="426dafdddbc86b73a7aed9ba3c51f66d3598021b289aa9e0ccf4784eb897a088"
COUNTY_SHA="81e42abc8d701e79643dad11d3b842d46d23526c0a4137a30135fe587a9e774c"
CEC_LAYER="https://services3.arcgis.com/bWPjFyq029ChCGur/arcgis/rest/services/Balancing_Authority/FeatureServer/0"
CEC_DATA_EDIT_UTC="2021-08-03"

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def http_json(url,params,*,timeout=100):
    url=url+"?"+urllib.parse.urlencode(params)
    req=urllib.request.Request(url,headers={"User-Agent":"C2-E3-B2-independent-CEC-geometry-audit/1.0",
                                           "Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=timeout) as res:
        data=res.read()
    payload=json.loads(data)
    if "error" in payload:raise ValueError("ArcGIS source error: "+repr(payload["error"]))
    return payload,data,url

def polygon_only(geom):
    from shapely.ops import unary_union
    if geom.is_empty:raise ValueError("Empty geometry")
    if geom.geom_type in ("Polygon","MultiPolygon"):return geom
    p=[g for g in geom.geoms if g.geom_type in ("Polygon","MultiPolygon") and not g.is_empty]
    if not p:raise ValueError("No polygonal geometry")
    return unary_union(p)

def stat(a,b):
    if not a.is_valid or not b.is_valid or a.area<=0 or b.area<=0:raise ValueError("Invalid area geometry")
    i=a.intersection(b).area
    u=a.union(b).area
    return {"area_km2":round(a.area/1e6,5),
            "intersection_km2":round(i/1e6,5),
            "iou":round(i/u,9),
            "source_area_covered_by_comparator":round(i/a.area,9),
            "comparator_area_covered_by_source":round(i/b.area,9)}

def evaluate(hifld_zip,candidate_geojson,outdir):
    import geopandas as gpd
    from shapely import make_valid
    from shapely.ops import transform
    from shapely.geometry import shape
    from pyproj import Transformer
    if sha(hifld_zip)!=HIFLD_SHA or sha(candidate_geojson)!=COUNTY_SHA:
        raise ValueError("Original HIFLD or PUDL/Census hash does not match audited originals")
    metadata,source_bytes,metadata_url=http_json(CEC_LAYER,{"f":"json"})
    updated=metadata.get("editingInfo",{}).get("lastEditDate")
    if metadata.get("name")!="Balancing Authority" or metadata.get("geometryType")!="esriGeometryPolygon":
        raise ValueError("CEC feature-layer metadata changed")
    payload,geojson_bytes,query_url=http_json(CEC_LAYER+"/query",
      {"where":"NAME='CALISO'","outFields":"*","returnGeometry":"true","outSR":"4326","f":"geojson"})
    features=payload.get("features")
    if not isinstance(features,list) or len(features)!=2:
        raise ValueError(f"Expected two CEC CALISO features; received {None if features is None else len(features)}")
    from shapely.ops import unary_union
    from shapely.validation import explain_validity
    components=[]
    feature_properties=[]
    component_diagnostics=[]
    for feature in features:
        properties=feature.get("properties",{})
        if str(properties.get("NAME"))!="CALISO":
            raise ValueError("Incorrect CEC feature name")
        g=shape(feature["geometry"])
        if g.is_empty:
            raise ValueError("Empty independent CEC source component")
        components.append(g)
        feature_properties.append(properties)
        component_diagnostics.append({
           "source_valid":bool(g.is_valid),
           "source_reason":explain_validity(g),
           "original_shape_type":g.geom_type,
           "source_objectid":properties.get("OBJECTID",feature.get("id"))})
    cec_variants={}
    for method,transformer in (("make_valid",make_valid),("buffer_zero",lambda g:g.buffer(0))):
        fixed=[]
        for g in components:
            q=polygon_only(transformer(g))
            if q.is_empty or not q.is_valid:raise ValueError("CEC diagnostic repair still invalid: "+method)
            fixed.append(q)
        merged=unary_union(fixed)
        if merged.is_empty or not merged.is_valid:
            raise ValueError("CEC diagnostic union invalid: "+method)
        cec_variants[method]=merged
    frame=gpd.read_file("zip://"+str(Path(hifld_zip).resolve())).to_crs("EPSG:4326")
    hits=frame[frame.ID.astype(str).str.strip()=="2775"]
    if len(hits)!=1 or "CALIFORNIA INDEPENDENT SYSTEM OPERATOR" not in str(hits.iloc[0].NAME).upper():
        raise ValueError("HIFLD source numeric ID/name crosswalk invalid")
    raw=hits.iloc[0].geometry
    if raw.is_valid:
        raise ValueError("Unexpected change in original CISO invalid topology")
    county=gpd.read_file(candidate_geojson).to_crs("EPSG:4326")
    cf=county[county.ba=="CISO"]
    if len(cf)!=1 or not cf.iloc[0].geometry.is_valid:
        raise ValueError("2024 source county candidate missing or invalid")
    project=Transformer.from_crs("EPSG:4326","EPSG:5070",always_xy=True).transform
    mv=transform(project,polygon_only(make_valid(raw)))
    bz=transform(project,polygon_only(raw.buffer(0)))
    cc=transform(project,cf.iloc[0].geometry)
    ca_mv=transform(project,cec_variants["make_valid"])
    ca_bz=transform(project,cec_variants["buffer_zero"])
    metrics={}
    for cec_label,cec_geom in (("CEC_make_valid",ca_mv),("CEC_buffer_zero",ca_bz)):
        metrics[cec_label+"_vs_HIFLD_make_valid"]=stat(cec_geom,mv)
        metrics[cec_label+"_vs_HIFLD_buffer_zero"]=stat(cec_geom,bz)
        metrics[cec_label+"_vs_2024_county_candidate"]=stat(cec_geom,cc)
        d=bz.difference(mv)
        metrics[cec_label+"_coverage_of_HIFLD_buffer_only"]={
           "area_km2":round(d.area/1e6,5),
           "inside_CEC_km2":round(d.intersection(cec_geom).area/1e6,5),
           "outside_CEC_km2":round(d.difference(cec_geom).area/1e6,5),
           "inside_CEC_fraction":round(d.intersection(cec_geom).area/d.area,9)}
    metrics["CEC_make_valid_vs_buffer_zero"]=stat(ca_mv,ca_bz)
    metrics["CEC_repair_symmetric_difference_km2"]=round(ca_mv.symmetric_difference(ca_bz).area/1e6,5)
    result={"status":"INDEPENDENT_CEC_CALISO_SOURCE_CONTRAST_ONLY_NO_MODEL_ADMISSION",
      "hifld_original_sha256":HIFLD_SHA,
      "pudl_2024_county_candidate_sha256":COUNTY_SHA,
      "CEC_layer_url":CEC_LAYER,"CEC_query_url":query_url,
      "CEC_metadata_json_sha256":hashlib.sha256(source_bytes).hexdigest(),
      "CEC_CALISO_geojson_sha256":hashlib.sha256(geojson_bytes).hexdigest(),
      "CEC_data_last_edit_date_reference":CEC_DATA_EDIT_UTC,
      "CEC_edit_timestamp_ms":updated,
      "CEC_geometry_valid":all(g.is_valid for g in components),
      "CEC_feature_count":len(features),
      "CEC_component_properties":feature_properties,
      "CEC_component_source_topology_diagnostics":component_diagnostics,
      "CEC_component_area_km2":[round(transform(project,g).area/1e6,5) for g in components],
      "CEC_component_union_method":"two exploratory repair scenarios, followed by union; neither method approved",
      "results":metrics,
      "CEC_geometry_repairs_approved":False,
      "CEC_source_historical_operational_vintage_approved":False,
      "HIFLD_repair_method_admitted":False,
      "ERA5_exposure_authorized":False,
      "E3_B2_model_training_authorized":False}
    outdir=Path(outdir)
    outdir.mkdir(parents=True,exist_ok=True)
    for filename,data in (("CEC_ARCGIS_LAYER_METADATA_ORIGINAL.json",source_bytes),
                          ("CEC_CALISO_GEOJSON_ORIGINAL.json",geojson_bytes)):
        dest=outdir/filename
        if dest.exists():raise FileExistsError("Refuse overwriting original CEC source")
        dest.write_bytes(data)
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--hifld-zip",required=True)
    p.add_argument("--county-candidate",required=True)
    p.add_argument("--outdir",required=True)
    args=p.parse_args()
    out=Path(args.outdir)
    result=evaluate(args.hifld_zip,args.county_candidate,out)
    dst=out/"INDEPENDENT_CEC_CALISO_SOURCE_CONTRAST_NOT_ADMITTED.json"
    if dst.exists():raise FileExistsError("Refuse overwriting CEC research evidence")
    dst.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))

if __name__=="__main__":main()
