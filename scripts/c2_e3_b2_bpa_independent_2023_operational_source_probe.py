#!/usr/bin/env python3
"""Preserve an independently published BPA BA 2023 5-min source workbook.

This is source/schema inventory only. Never equate BPA operational load and EIA
930 BPAT without time-alignment/unit/definition validation. Not spatial data.
"""
from __future__ import annotations
import argparse,hashlib,json,urllib.request
from pathlib import Path

ORIGINAL_URL="https://transmission.bpa.gov/business/operations/wind/OPITabularReports/WindGenTotalLoadYTD_2023.xlsx"

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output-dir",required=True)
    args=p.parse_args()
    output=Path(args.output_dir)
    output.mkdir(parents=True,exist_ok=True)
    file=output/"BPA_BAA_2023_ORIGINAL_5MIN_OPERATIONAL_WORKBOOK.xlsx"
    if file.exists():raise FileExistsError("Refuse source overwrite")
    req=urllib.request.Request(ORIGINAL_URL,headers={"User-Agent":"C2-source-contrast/1.0"})
    with urllib.request.urlopen(req,timeout=120) as res:
        body=res.read(60*1024*1024+1)
        ctype=res.headers.get("Content-Type","")
        final_url=res.geturl()
    if len(body)>60*1024*1024:raise ValueError("Source larger than 60 MiB budget")
    if not body.startswith(b"PK\x03\x04"):raise ValueError("Not an XLSX workbook; source not silently substituted")
    file.write_bytes(body)
    import openpyxl
    from zipfile import ZipFile
    with ZipFile(file) as archive:
        if archive.testzip() is not None:raise ValueError("Corrupt XLSX ZIP member")
    wb=openpyxl.load_workbook(file,read_only=True,data_only=True)
    worksheets=[]
    for sh in wb:
        rows=sh.iter_rows(values_only=True)
        first=[]
        sampled=0
        for row in rows:
            sampled+=1
            if sampled<=7:
                first.append([str(v)[:80] if v is not None else None for v in row[:20]])
        worksheets.append({"sheet":sh.title,"row_count":sh.max_row,
                           "column_count":sh.max_column,"first_seven_rows_first_twenty_columns":first})
    wb.close()
    audit={"status":"INDEPENDENT_BPA_2023_OPERATIONAL_FIVE_MINUTE_SOURCE_SCHEMA_ONLY",
           "original_url":ORIGINAL_URL,"returned_url":final_url,
           "original_xlsx_sha256":hashlib.sha256(body).hexdigest(),
           "original_xlsx_size_bytes":len(body),"reported_content_type":ctype,
           "worksheet_schema_inventory":worksheets,
           "BPA_load_matches_EIA930_BPAT_proven":False,
           "original_workbook_time_basis_verified":False,
           "source_measurement_units_verified":False,
           "historical_BPAT_BAA_polygon_provided":False,
           "ERA5_weights_authorized":False,
           "E3_B2_model_training_authorized":False}
    dest=output/"BPA_2023_ORIGINAL_SOURCE_WORKBOOK_SCHEMA_AUDIT.json"
    if dest.exists():raise FileExistsError("Refuse audit overwrite")
    dest.write_text(json.dumps(audit,indent=2)+"\n")
    print(json.dumps(audit,indent=2))

if __name__=="__main__":
    main()
