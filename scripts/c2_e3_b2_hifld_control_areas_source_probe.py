#!/usr/bin/env python3
"""Verify whether archived nationwide HIFLD Control Areas source is downloadable.

Fail closed: a public landing-page citation is NOT a successfully acquired
GeoJSON ZIP. Never infer BA geometry from an unverified link or county union.
"""
import argparse,hashlib,json,urllib.request,zipfile,io
from datetime import datetime,timezone
from pathlib import Path

LANDING="https://www.datalumos.org/datalumos/project/239072/version/V1/view?path=%2Fdatalumos%2F239072%2Ffcr%3Aversions%2FV1%2Fcontrol-areas-geojson.zip&type=file"
DOWNLOAD="https://www.datalumos.org/datalumos/project/239072/version/V1/download/terms?path=%2Fdatalumos%2F239072%2Ffcr%3Aversions%2FV1%2Fcontrol-areas-geojson.zip&type=file"
CITATION="https://doi.org/10.3886/E239072V1-192920"

def audit(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    status={"status":"HIFLD_CONTROL_AREAS_SOURCE_DOWNLOAD_NOT_YET_VALIDATED",
      "distribution_doi":CITATION,"datalumos_landing_page":LANDING,
      "datalumos_download_terms_url":DOWNLOAD,
      "retrieval_UTC":datetime.now(timezone.utc).isoformat(),
      "verified_zip_source":False,"HIFLD_geospatial_features_inspected":False,
      "genuine_national_BA_crosswalk_verified":False,
      "2020_2025_historical_source_vintage_verified":False,
      "PUDL_2024_spatial_IoU_calculated":False,
      "historical_BA_geography_approved":False,
      "ERA5_exposure_authorized":False,
      "model_training_authorized":False}
    raw=None
    try:
        req=urllib.request.Request(DOWNLOAD,headers={"User-Agent":"C2-E3-B2-historical-geometry-evidence-audit/1.0",
             "Accept":"application/zip,application/octet-stream;q=0.9,*/*;q=0.5"})
        with urllib.request.urlopen(req,timeout=40) as resp:
            status["http_status"]=resp.status
            status["final_url"]=resp.url
            status["response_content_type"]=resp.headers.get("Content-Type","")
            raw=resp.read(30_000_001)
        status["response_bytes"]=len(raw)
        status["download_complete_within_30MB_limit"]=len(raw)<=30_000_000
        if len(raw)>30_000_000:raise ValueError("Unexpected oversized response")
        if not zipfile.is_zipfile(io.BytesIO(raw)):
            status["blocker"]="Provided web download terms route does not return an actual ZIP. Do not bypass use conditions."
            return status
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            files=z.namelist()
            status["archive_member_names"]=files[:30]
            if not any(n.lower().endswith(".geojson") for n in files):
                status["blocker"]="ZIP is not a verifiable HIFLD Control Areas GeoJSON ZIP"
                return status
        archive=out/"HIFLD_Control_Areas_REAL_original_GeoJSON_archive.zip"
        archive.write_bytes(raw)
        status["verified_zip_source"]=True
        status["original_zip_sha256"]=hashlib.sha256(raw).hexdigest()
        status["status"]="ORIGINAL_ARCHIVE_BYTES_FETCHED_NOT_BA_CROSSWALK"
        return status
    except Exception as exc:
        status["blocker_type"]=type(exc).__name__
        status["blocker_detail"]=str(exc)[:400]
        return status
    finally:
        (out/"HIFLD_SOURCE_AVAILABILITY_AUDIT.json").write_text(json.dumps(status,indent=2)+"\n")
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",required=True)
    a=p.parse_args();res=audit(a.out);print(json.dumps(res,indent=2))
if __name__=="__main__":main()
