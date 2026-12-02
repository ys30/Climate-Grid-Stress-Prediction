#!/usr/bin/env python3
"""Figures from checked-in SOURCE-VERIFIED C2 E2 report tables, not invented data.

Outputs publication-friendly PNG/PDF/SVG and locked CSV figure data.
Run: python -m scripts.c2_e2_manuscript_figures --out figures/c2_e2
The report input paths default to tracked Markdown verification reports.
"""
import argparse
import csv
import re
from pathlib import Path

BAS=("CISO","AZPS","BPAT")
PROXIES=("A","B","C")

def markdown_rows(file,expected_cols):
    lines=Path(file).read_text(encoding="utf-8").splitlines()
    out=[]
    for line in lines:
        if not line.startswith("| "):continue
        cells=[c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells)==expected_cols and cells[0] in BAS and cells[1] in PROXIES:
            out.append(cells)
    return out

def load_main(path):
    raw=markdown_rows(path,7)
    if len(raw)!=9:raise ValueError("main Table 1 must have exactly nine BA/proxy rows")
    data=[]
    for cells in raw:
        numerator,denominator=map(int,cells[2].split("/"))
        if not (0<numerator<=denominator):raise ValueError("invalid matching coverage")
        data.append({"ba":cells[0],"proxy":cells[1],"matched_days":numerator,
            "original_event_days":denominator,"coverage_pct":100*numerator/denominator,
            "day_weighted_ape_pp":float(cells[3].replace("−","-")),
            "episode_equal_ape_pp":float(cells[4].replace("−","-"))})
    keyset={(r["ba"],r["proxy"]) for r in data}
    if keyset!={(b,p) for b in BAS for p in PROXIES}:
        raise ValueError("original BA/proxy coverage incomplete")
    for ba,expected in (("CISO",17),("AZPS",16),("BPAT",18)):
        if any(r["original_event_days"]!=expected for r in data if r["ba"]==ba):
            raise ValueError("original frozen event day count changed")
    return data

def load_decomposition(path):
    raw=markdown_rows(path,9)
    if len(raw)!=9:raise ValueError("two-order verified report must have nine rows")
    result=[]
    for c in raw:
        def number(s):return float(s.replace("−","-"))
        result.append({"ba":c[0],"proxy":c[1],
            "total_pp":number(c[2]),
            "forward_substitution_pp":number(c[3]),
            "forward_coverage_pp":number(c[4]),
            "reverse_substitution_pp":number(c[5]),
            "reverse_coverage_pp":number(c[6]),
            "symmetric_substitution_pp":number(c[7]),
            "symmetric_coverage_pp":number(c[8])})
    # Avoid accidentally parsing unrelated eight-column table: verify original totals.
    expected={("CISO","A"):0.491167,("CISO","B"):0.174674,("CISO","C"):0.162549,
        ("AZPS","A"):0.112632,("AZPS","B"):0.084149,("AZPS","C"):0.055669,
        ("BPAT","A"):0.015695,("BPAT","B"):0.120654,("BPAT","C"):-0.042739}
    if {(r["ba"],r["proxy"]) for r in result}!=set(expected):
        raise ValueError("BA/proxy source grid incomplete")
    for r in result:
        k=r["ba"],r["proxy"]
        if abs(r["total_pp"]-expected[k])>2e-6:raise ValueError("unexpected source report total")
        # The last column is the replacement component; coverage is the mean of
        # forward and reverse coverage in the verified source output.
        coverage=(r["forward_coverage_pp"]+r["reverse_coverage_pp"])/2
        if abs(r["symmetric_coverage_pp"]-coverage)>3e-6:
            raise ValueError("symmetric coverage disagrees with two verified directions")
        if abs(r["symmetric_substitution_pp"]+r["symmetric_coverage_pp"]-r["total_pp"])>3e-6:
            raise ValueError("source symmetric accounting does not reconcile")
    return result

def save_table(path,rows):
    with path.open("w",newline="",encoding="utf-8") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)

def render(main,decomp,destination):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    destination.mkdir(parents=True,exist_ok=True)
    save_table(destination/"figure_coverage_data.csv",main)
    save_table(destination/"figure_decomposition_data.csv",decomp)
    labels=[b+"-"+p for b in BAS for p in PROXIES]
    coverage={(r["ba"],r["proxy"]):r for r in main}
    comp={(r["ba"],r["proxy"]):r for r in decomp}

    fig,ax=plt.subplots(figsize=(10.5,4.5))
    y=np.arange(len(labels))
    vals=[coverage[(b,p)]["coverage_pct"] for b in BAS for p in PROXIES]
    ax.barh(y,vals)
    ax.set_yticks(y,labels=labels);ax.invert_yaxis()
    ax.set_xlim(0,116)
    ax.set_xlabel("Original event BA-days matched (%)")
    ax.set_title("E2 reference scenario: historical matching coverage")
    for i,(b,p) in enumerate((b,p) for b in BAS for p in PROXIES):
        r=coverage[(b,p)]
        ax.text(vals[i]+1.5,i,f'{r["matched_days"]}/{r["original_event_days"]}',va="center",fontsize=9)
    ax.grid(axis="x",alpha=0.25)
    fig.tight_layout()
    for ext in ("png","pdf","svg"):fig.savefig(destination/("figure_2_matchability."+ext),dpi=250)
    plt.close(fig)

    fig,ax=plt.subplots(figsize=(10.5,4.8))
    assign=np.array([comp[(b,p)]["symmetric_substitution_pp"] for b in BAS for p in PROXIES])
    cover=np.array([comp[(b,p)]["symmetric_coverage_pp"] for b in BAS for p in PROXIES])
    width=0.36;x=np.arange(len(labels))
    ax.bar(x-width/2,assign,width,label="Common-event control substitution")
    ax.bar(x+width/2,cover,width,label="Coverage / denominator residual")
    ax.axhline(0,linewidth=0.9)
    ax.set_xticks(x,labels=labels)
    ax.set_ylabel("Mean retrospective APE contrast component (pp)")
    ax.set_title("E2 two-order accounting: 600 original-episode bootstrap draws")
    ax.legend(frameon=False,fontsize=9)
    ax.grid(axis="y",alpha=0.25)
    fig.tight_layout()
    for ext in ("png","pdf","svg"):fig.savefig(destination/("figure_3_two_order_components."+ext),dpi=250)
    plt.close(fig)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--main-table",default="reports/C2_E2_VERIFIED_MANUSCRIPT_MAIN_TABLE.md")
    parser.add_argument("--two-order",default="reports/C2_E2_VERIFIED_TWO_ORDER_COMMON_SUPPORT_RESULTS.md")
    parser.add_argument("--out",default="figures/c2_e2")
    args=parser.parse_args()
    data=load_main(args.main_table)
    decomposition=load_decomposition(args.two_order)
    render(data,decomposition,Path(args.out))
    print("Generated source-verified Figure 2 and Figure 3 (PNG, PDF, SVG)")

if __name__=="__main__":main()
