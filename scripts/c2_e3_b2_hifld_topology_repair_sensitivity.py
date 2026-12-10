#!/usr/bin/env python3
"""Independent, source-hashed exploratory topology repair sensitivity for four C2 BAs.

The two methods are NOT substitutes for reviewed operational BA boundaries.
Output is diagnostic-only. Never silently promote repaired geometry into
scientific ERA5 weights or retrospective/future model covariates.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

IDS = {
    "AZPS": ("803", "ARIZONA PUBLIC SERVICE"),
    "BPAT": ("1738", "BONNEVILLE POWER"),
    "CISO": ("2775", "CALIFORNIA INDEPENDENT SYSTEM OPERATOR"),
    "SRP": ("16572", "SALT RIVER PROJECT"),
}
EXPECTED_HIFLD_SHA = "426dafdddbc86b73a7aed9ba3c51f66d3598021b289aa9e0ccf4784eb897a088"
EXPECTED_COUNTY_SHA = "81e42abc8d701e79643dad11d3b842d46d23526c0a4137a30135fe587a9e774c"


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def polygonal(g):
    """Retain only polygonal pieces, recursively, without silently using linework."""
    from shapely.ops import unary_union

    if g is None or g.is_empty:
        raise ValueError("Empty repaired geometry")
    if g.geom_type in ("Polygon", "MultiPolygon"):
        return g
    pieces = []
    for part in getattr(g, "geoms", []):
        if part.geom_type in ("Polygon", "MultiPolygon") and not part.is_empty:
            pieces.append(part)
        elif hasattr(part, "geoms"):
            pieces.append(polygonal(part))
    if not pieces:
        raise ValueError("Repair returned no polygonal components")
    return unary_union(pieces)


def score(a, b):
    """Areas and intersection fractions are only meaningful for valid projected shapes."""
    if any(g.is_empty or not g.is_valid or g.area <= 0 for g in (a, b)):
        raise ValueError("Invalid or empty projected polygon in comparison")
    i = a.intersection(b).area
    u = a.union(b).area
    return {
        "area_km2": round(a.area / 1e6, 5),
        "intersection_km2": round(i / 1e6, 5),
        "iou": round(i / u, 9),
        "hifld_covered_by_county_fraction": round(i / a.area, 9),
        "county_covered_by_hifld_fraction": round(i / b.area, 9),
    }


def execute(hifld_zip, county_geojson, county_audit):
    import geopandas as gpd
    from pyproj import Transformer
    from shapely import make_valid
    from shapely.ops import transform
    from shapely.validation import explain_validity

    if sha256(hifld_zip) != EXPECTED_HIFLD_SHA:
        raise ValueError("Original national HIFLD ZIP changed; source re-review required")
    if sha256(county_geojson) != EXPECTED_COUNTY_SHA:
        raise ValueError("Original 2024 candidate geometry changed; source re-review required")
    audit = json.loads(Path(county_audit).read_text())
    if audit.get("candidate_geometry_geojson_sha256") != EXPECTED_COUNTY_SHA:
        raise ValueError("Original PUDL/Census candidate audit SHA mismatch")
    if audit.get("source_year") != 2024 or audit.get("model_training_authorized") is not False:
        raise ValueError("2024 source provenance or no-model gate invalid")

    hf = gpd.read_file("zip://" + str(Path(hifld_zip).resolve()))
    counties = gpd.read_file(county_geojson)
    if hf.crs is None or counties.crs is None:
        raise ValueError("Geographic CRS absent")
    if not {"ID", "NAME", "geometry"}.issubset(hf.columns):
        raise ValueError("Original HIFLD IDs not present")
    if not {"ba", "geometry"}.issubset(counties.columns):
        raise ValueError("BA county candidate identifiers not present")
    if len(counties) != 4 or set(counties["ba"]) != set(IDS):
        raise ValueError("Expected exactly the four predeclared candidate BA polygons")

    hf, counties = hf.to_crs("EPSG:4326"), counties.to_crs("EPSG:4326")
    project = Transformer.from_crs("EPSG:4326", "EPSG:5070", always_xy=True).transform
    output = {
        "status": "REPAIR_METHOD_SENSITIVITY_EXPLORATORY_NOT_MODEL_ADMISSION",
        "original_hifld_sha256": sha256(hifld_zip),
        "original_county_sha256": sha256(county_geojson),
        "original_county_audit_sha256": sha256(county_audit),
        "methods": ["original_if_valid", "make_valid_polygonal", "buffer_zero_polygonal"],
        "ba_results": {},
        "historical_operational_BA_geometry_approved": False,
        "historical_HIFLD_repair_approved": False,
        "ERA5_area_weights_approved": False,
        "E3_B2_model_training_authorized": False,
    }
    for ba, (identity, expected_name) in IDS.items():
        matches = hf[hf["ID"].astype(str).str.strip() == identity]
        if len(matches) != 1 or expected_name not in str(matches.iloc[0]["NAME"]).upper():
            raise ValueError(f"Unverified historical HIFLD BA match: {ba}")
        raw = matches.iloc[0].geometry
        county = counties[counties["ba"] == ba].iloc[0].geometry
        if raw is None or raw.is_empty or county is None or county.is_empty or not county.is_valid:
            raise ValueError(f"Original BA geometry missing or county invalid: {ba}")
        b = transform(project, county)
        is_valid = bool(raw.is_valid)
        variants = {}
        if is_valid:
            variants["original_if_valid"] = raw
        for name, raw_candidate in (
            ("make_valid_polygonal", make_valid(raw)),
            ("buffer_zero_polygonal", raw.buffer(0)),
        ):
            candidate = polygonal(raw_candidate)
            if candidate.is_empty or not candidate.is_valid:
                raise ValueError(f"Repair {name} failed for {ba}")
            variants[name] = candidate

        scored = {name: score(transform(project, g), b) for name, g in variants.items()}
        mv = transform(project, variants["make_valid_polygonal"])
        bz = transform(project, variants["buffer_zero_polygonal"])
        intersection = mv.intersection(bz).area
        union = mv.union(bz).area
        disagreement = mv.symmetric_difference(bz).area
        output["ba_results"][ba] = {
            "source_valid": is_valid,
            "source_error": "Valid Geometry" if is_valid else explain_validity(raw),
            "source_reported_year": str(matches.iloc[0].get("YEAR", "")),
            "source_validation_date": str(matches.iloc[0].get("VAL_DATE", "")),
            "source_invalid_area_is_unreliable": not is_valid,
            "county_candidate_area_km2": round(b.area / 1e6, 5),
            "methods": scored,
            "make_valid_vs_buffer_zero": {
                "area_difference_km2_buffer_minus_make_valid": round((bz.area - mv.area) / 1e6, 5),
                "symmetric_difference_km2": round(disagreement / 1e6, 5),
                "method_to_method_iou": round(intersection / union, 9),
                "county_contrast_iou_difference_buffer_minus_make_valid":
                    round(scored["buffer_zero_polygonal"]["iou"] - scored["make_valid_polygonal"]["iou"], 9),
            },
            "source_geometry_repaired_for_diagnostic_only": not is_valid,
        }
    return output


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--hifld-zip", required=True)
    p.add_argument("--county-geojson", required=True)
    p.add_argument("--county-audit", required=True)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    destination = Path(a.out)
    if destination.exists():
        raise FileExistsError("Never overwrite source-based diagnostic")
    destination.parent.mkdir(parents=True, exist_ok=True)
    result = execute(a.hifld_zip, a.county_geojson, a.county_audit)
    destination.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
