#!/usr/bin/env python3
"""Independently test PASDA HIFLD-derived Control Areas for WESTERN BA coverage.

An independent public MapServer can contain genuine HIFLD-derived polygons but
its service's *layer extent* may be Pennsylvania/eastern US only. Reject use as
AZPS/BPAT/CISO/SRP geometry if their western-US point anchors are outside.
This is an access/suitability diagnostic, not county-union HIFLD IoU.
"""
import argparse,hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from urllib.request import urlopen,Request

BASE="https://mapservices.pasda.psu.edu/server/rest/services/pasda/HIFLD_FEMA_PA/MapServer/31"
# Broad representative *diagnostic anchor points*, not service-area boundaries.
ANCHORS={"AZPS":(-112.1,33.5),"BPAT":(-122.7,45.5),
         "CISO":(-121.5,38.5),"SRP":(-111.8,33.4)}

def evaluate(layer):
    e=layer.get("extent",{})
    result={"layer_name":layer.get("name"),"layer_id":layer.get("id"),
            "geometryType":layer.get("geometryType"),
            "extent":{k:e.get(k) for k in ("xmin","xmax","ymin","ymax")},
            "spatialReference":e.get("spatialReference",{}),
            "layer_fields":[x.get("name") for x in layer.get("fields",[])],
            "BA_anchor_coverage":{}}
    if not all(isinstance(e.get(k),(int,float)) for k in ("xmin","xmax","ymin","ymax")):
        result["suitability"]="UNRESOLVED_BAD_EXTENT"
        return result
    for ba,(lon,lat) in ANCHORS.items():
        result["BA_anchor_coverage"][ba]=e["xmin"]<=lon<=e["xmax"] and e["ymin"]<=lat<=e["ymax"]
    result["layer_extends_to_all_four_BA_anchors"]=all(result["BA_anchor_coverage"].values())
    result["layer_extends_to_any_four_BA_anchor"]=any(result["BA_anchor_coverage"].values())
    result["suitability"]=("POSSIBLE_WESTERN_COVERAGE_UNREVIEWED"
       if result["layer_extends_to_all_four_BA_anchors"]
       else "NOT_AN_AZPS_BPAT_CISO_SRP_NATIONAL_BOUNDARY_REPLACEMENT")
    return result

def run(out):
    out=Path(out)
    if out.exists():raise FileExistsError("No overwrite of live source metadata")
    out.mkdir(parents=True)
    status={"source":BASE,"retrieved_UTC":datetime.now(timezone.utc).isoformat(),
            "actual_layer_metadata_acquired":False,
            "PASDA_layer_evaluated":False,
            "independent_full_western_US_HIFLD_geometry_acquired":False,
            "HIFLD_vs_PUDL_IoU_calculated":False,
            "historical_BA_geometry_approved":False,
            "ERA5_model_exposure_authorized":False}
    try:
        with urlopen(Request(BASE+"?f=pjson",headers={
            "User-Agent":"ClimateGridStress-C2-HIFLD-public-service-suitability/1.0",
            "Accept":"application/json"}),timeout=40) as resp:
            raw=resp.read(2000000)
        source=json.loads(raw)
        if source.get("error") or source.get("geometryType")!="esriGeometryPolygon":
            raise ValueError("No usable polygon layer metadata")
        p=out/"PASDA_HIFLD_CONTROL_AREAS_31_ORIGINAL_METADATA.json"
        p.write_bytes(raw)
        status["original_metadata_sha256"]=hashlib.sha256(raw).hexdigest()
        status["actual_layer_metadata_acquired"]=True
        status["PASDA_layer_evaluated"]=True
        status["spatial_suitability"]=evaluate(source)
    except Exception as exc:
        status["access_or_schema_error_type"]=type(exc).__name__
        status["access_or_schema_error"]=str(exc)[:300]
    (out/"GEOGRAPHIC_ELIGIBILITY_NOT_MODEL_ADMISSION.json").write_text(json.dumps(status,indent=2)+"\n")
    print(json.dumps(status,indent=2))
    return status

def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True)
    a=p.parse_args();run(a.out)
if __name__=="__main__":main()
