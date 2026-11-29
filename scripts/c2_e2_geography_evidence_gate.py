"""Fail-closed evidence audit for candidate BA weather geometries.

Engineering verification cannot itself approve historical BA-load exposures.
"""
import argparse,hashlib,json
from itertools import combinations
from pathlib import Path
BAS=("AZPS","BPAT","CISO","SRP")
REVIEWS=("historical_vintage","code_crosswalk","topology_repair","spatial_overlap","exposure_interpretation")
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def audit(geometry,evidence,root):
    from shapely.geometry import shape
    from shapely.ops import unary_union,transform
    from pyproj import Transformer
    geometry,evidence,root=map(Path,(geometry,evidence,root))
    g=json.loads(geometry.read_text());e=json.loads(evidence.read_text())
    checks={}
    checks["geometry_sha"]=sha(geometry)==e.get("geometry_sha256")
    checks["source_vintage"]=bool(e.get("source_vintage")) and e.get("target_years")==list(range(2020,2026))
    checks["source_license"]=bool(e.get("license")) and str(e.get("source_url","")).startswith("https://")
    polys={ba:[] for ba in BAS};invalid=[]
    for i,feature in enumerate(g.get("features",[]) if g.get("type")=="FeatureCollection" else []):
        ba=feature.get("properties",{}).get("ba")
        if ba not in BAS:invalid.append((i,"unknown BA"));continue
        polygon=shape(feature["geometry"])
        if polygon.is_empty or not polygon.is_valid or polygon.geom_type not in ("Polygon","MultiPolygon"):
            invalid.append((i,"invalid geometry"))
        else:polys[ba].append(polygon)
    checks["valid_four_ba_geojson"]=not invalid and all(polys.values())
    projection=Transformer.from_crs("EPSG:4326","EPSG:5070",always_xy=True).transform
    projected={ba:transform(projection,unary_union(x)) for ba,x in polys.items() if x}
    overlap=[]
    for a,b in combinations(BAS,2):
        if a not in projected or b not in projected:continue
        aa,bb=projected[a],projected[b];i=aa.intersection(bb).area
        overlap.append({"a":a,"b":b,"intersection_km2":round(i/1e6,5),
                        "a_overlap_fraction":round(i/aa.area,8) if aa.area else None,
                        "b_overlap_fraction":round(i/bb.area,8) if bb.area else None})
    reviews=[]
    for name in REVIEWS:
        item=e.get("reviews",{}).get(name,{})
        rel=item.get("file");valid=False
        if isinstance(rel,str) and rel and not Path(rel).is_absolute():
            p=(root/rel).resolve()
            if p.is_relative_to(root.resolve()) and p.is_file():
                valid=sha(p)==item.get("sha256")
        reviews.append({"name":name,"sha_pinned_document_present":valid,
                        "signed":item.get("reviewed") is True and bool(item.get("reviewer"))})
    checks["five_sha_pinned_review_documents"]=all(x["sha_pinned_document_present"] for x in reviews)
    checks["five_signed_reviews"]=all(x["signed"] for x in reviews)
    checks["explicit_historical_boundary_approval"]=e.get("historical_boundaries_approved") is True
    checks["defined_exposure_estimand"]=e.get("target_estimand") in (
        "BA_area_weighted_2m_temperature","BA_residential_population_weighted_2m_temperature",
        "BA_utility_load_weighted_2m_temperature")
    return {"model_admission":"BLOCKED_PENDING_INDEPENDENT_SCIENTIFIC_APPROVAL",
            "evidence_complete":all(checks.values()),"checks":checks,
            "reviews":reviews,"source_geometry_problems":invalid,
            "source_polygon_pairwise_overlap":overlap,
            "limit":"Verified file hashes and overlap cannot establish true operating BA borders or load relevance."}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--geometry",type=Path,required=True)
    p.add_argument("--evidence",type=Path,required=True)
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if a.output.exists():p.error("output already exists")
    result=audit(a.geometry,a.evidence,a.root)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({"status":result["model_admission"],"checks":result["checks"]},indent=2))
    if not result["evidence_complete"]:raise SystemExit(2)
if __name__=="__main__":main()
