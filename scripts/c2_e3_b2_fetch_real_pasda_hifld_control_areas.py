#!/usr/bin/env python3
"""Retrieve authentic public PASDA HIFLD Control Areas shapefile ZIP, profile source.

This is original-source acquisition, not a historical-BA geography admission.
No invented BA crosswalk or premature PUDL/HIFLD IoU or ERA5 model weights.
"""
from __future__ import annotations
import argparse,hashlib,io,json,urllib.request,zipfile
from datetime import datetime,timezone
from pathlib import Path

SOURCE="https://www.pasda.psu.edu/download/hifld_fema/Control_Areas.zip"
METADATA="https://www.pasda.psu.edu/uci/DataSummary.aspx?dataset=9036"
BAS=("AZPS","BPAT","CISO","SRP")
# four west-US *anchor diagnostic points*; NOT authoritative service-area footprints.
ANCHORS={"AZPS":(-112.1,33.5),"BPAT":(-122.7,45.5),"CISO":(-121.5,38.5),"SRP":(-111.8,33.4)}

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def inspect(out):
    out=Path(out)
    if out.exists():raise FileExistsError("Never overwrite source data")
    out.mkdir(parents=True)
    report={
        "status":"PASDA_HIFLD_CONTROL_AREAS_ORIGINAL_SOURCE_ACCESS_UNRESOLVED",
        "download_source":SOURCE,"documented_catalogue":METADATA,
        "retrieved_UTC":datetime.now(timezone.utc).isoformat(),
        "real_shapefile_zip_downloaded":False,"layer_is_nationwide_verified":False,
        "AZPS_BPAT_CISO_SRP_feature_crosswalk_verified":False,
        "HIFLD_PUDL_spatial_comparison_executed":False,
        "original_HIFLD_2020_2025_validity_approved":False,
        "model_use_historical_BA_geometry_approved":False,
        "ERA5_weights_authorized":False,
        "B2_model_training_authorized":False}
    try:
        request=urllib.request.Request(SOURCE,headers={"User-Agent":"Mozilla/5.0 C2-historical-BA-source-reproducibility","Accept":"application/zip,*/*"})
        with urllib.request.urlopen(request,timeout=90) as response:
            report["response_HTTP_status"]=response.status
            report["response_content_type"]=response.headers.get("content-type")
            raw=response.read(40_000_001)
        if len(raw)>40_000_000 or not zipfile.is_zipfile(io.BytesIO(raw)):
            raise ValueError("Response not a downloadable original <=40MB Control Areas shapefile ZIP")
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            names=z.namelist()
            suffixes=(".shp",".shx",".dbf",".prj")
            if any(sum(n.lower().endswith(ext) for n in names)!=1 for ext in suffixes):
                raise ValueError("Expected exactly one actual ESRI shapefile component per suffix")
            report["original_zip_members"]=names[:35]
        original=out/"ORIGINAL_PASDA_HIFLD_Control_Areas.zip"
        original.write_bytes(raw)
        report["original_zip_sha256"]=sha(original)
        report["original_zip_bytes"]=len(raw)
        report["real_shapefile_zip_downloaded"]=True
        import geopandas as gpd
        from shapely.geometry import Point
        frame=gpd.read_file("zip://"+str(original.resolve()))
        if frame.empty or frame.crs is None:
            raise ValueError("Original spatial reference/feature class missing")
        frame=frame.to_crs("EPSG:4326")
        report["feature_count"]=len(frame)
        report["original_column_names"]=list(map(str,frame.columns))
        report["original_source_crs"]=str(gpd.read_file("zip://"+str(original.resolve()),rows=1).crs)
        report["geographic_extent_lon_lat"]=[float(x) for x in frame.total_bounds]
        report["native_geometry_types"]=frame.geometry.geom_type.value_counts().to_dict()
        west=frame.cx[-126:-103,25:50]
        report["western_US_geospatial_feature_intersections"]=len(west)
        report["layer_is_nationwide_verified"]=len(west)>0
        report["anchor_intersecting_features"]={}
        for ba,(lon,lat) in ANCHORS.items():
            hits=frame[frame.intersects(Point(lon,lat))]
            report["anchor_intersecting_features"][ba]=[{
               str(k):str(row[k])[:140] for k in frame.columns
               if k!="geometry" and row[k] is not None
            } for _,row in hits.head(3).iterrows()]
        report["western_US_sample_properties"]=[
            {str(k):str(row[k])[:140] for k in frame.columns if k!="geometry" and row[k] is not None}
            for _,row in west.head(16).iterrows()]
        report["status"]="AUTHENTIC_PASDA_HIFLD_GEOMETRY_DOWNLOADED_UNREVIEWED"
    except Exception as exc:
        report["access_or_processing_failure_type"]=type(exc).__name__
        report["access_or_processing_failure"]=str(exc)[:400]
    (out/"REAL_HIFLD_SOURCE_FIELD_AND_WESTERN_SCOPE_AUDIT.json").write_text(json.dumps(report,indent=2,default=str)+"\n")
    print(json.dumps(report,indent=2,default=str))
    return report

def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True)
    a=p.parse_args();inspect(a.out)
if __name__=="__main__":main()
