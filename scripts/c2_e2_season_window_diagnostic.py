#!/usr/bin/env python3
"""Quality-screened 2023 historical day vs 2024 episode matching sensitivity.

Input CSV columns: event_days: ba,episode_id,date_utc,peak_mw,ape_pct;
controls: ba,date_utc,peak_mw,ape_pct. Inputs must be from verified archives.
No original data retrieval is performed. Descriptive only, not causal.
"""
import argparse,csv,json
from collections import defaultdict
from datetime import date
from pathlib import Path
from scipy.optimize import linear_sum_assignment
WINDOWS=('same_month','adjacent_month','calendar_quarter')
RULES=('any_day','weektype','exact_weekday')

def calendar_ok(e,c,window,rule):
    if window=='same_month':valid=e.month==c.month
    elif window=='adjacent_month':valid=min((e.month-c.month)%12,(c.month-e.month)%12)<=1
    elif window=='calendar_quarter':valid=(e.month-1)//3==(c.month-1)//3
    else:raise ValueError('bad calendar window')
    if not valid:return False
    if rule=='any_day':return True
    if rule=='weektype':return (e.weekday()<5)==(c.weekday()<5)
    if rule=='exact_weekday':return e.weekday()==c.weekday()
    raise ValueError('bad weekday rule')

def read(path,kind):
    fields=('ba','date_utc','peak_mw','ape_pct')+(('episode_id',) if kind=='event' else ())
    with Path(path).open(newline='',encoding='utf-8-sig') as f:
        reader=csv.DictReader(f)
        if not set(fields).issubset(reader.fieldnames or []):raise ValueError('required columns missing')
        out=[];seen=set()
        for row in reader:
            d=date.fromisoformat(row['date_utc']);ba=row['ba'];p=float(row['peak_mw']);ape=float(row['ape_pct'])
            if p<=0 or not (0<=ape<10000):raise ValueError('invalid input values')
            if kind=='event' and d.year!=2024:raise ValueError('event year must be 2024')
            if kind=='control' and d.year!=2023:raise ValueError('control year must be 2023')
            if (ba,d) in seen:raise ValueError('duplicate BA date')
            seen.add((ba,d));out.append({'ba':ba,'date':d,'peak':p,'ape':ape,'episode':row.get('episode_id','')})
    return out

def assignment(events,controls,window,rule,cal):
    import numpy as np
    n,m=len(events),len(controls);matrix=np.full((n,m+n),1e6);candidates=[]
    for i,e in enumerate(events):
        k=0
        for j,c in enumerate(controls):
            if not calendar_ok(e['date'],c['date'],window,rule):continue
            gap=abs(c['peak']/e['peak']-1)
            if gap<=cal+1e-12:matrix[i,j]=gap+1e-9*j+1e-12*i;k+=1
        matrix[i,m+i]=1000;candidates.append(k)
    ri,ci=linear_sum_assignment(matrix)
    assigned={int(i):int(j) for i,j in zip(ri,ci) if j<m and matrix[i,j]<1000}
    if len(assigned)!=len(set(assigned.values())):raise AssertionError('control reused')
    return candidates,assigned

def analyze(events,controls,calipers=(.05,.10,.20)):
    summary=[];days=[]
    for ba in sorted({r['ba'] for r in events}):
        ev=sorted((x for x in events if x['ba']==ba),key=lambda x:x['date'])
        co=sorted((x for x in controls if x['ba']==ba),key=lambda x:x['date'])
        if not co:raise ValueError(f'{ba}: no 2023 controls')
        for window in WINDOWS:
            for rule in RULES:
                for cal in calipers:
                    counts,matches=assignment(ev,co,window,rule,cal);eps=defaultdict(list);diff=[]
                    for i,x in enumerate(ev):
                        c=co[matches[i]] if i in matches else None
                        status='matched' if c else 'no_candidate' if counts[i]==0 else 'control_competition'
                        eps[x['episode']].append(status)
                        contrast=x['ape']-c['ape'] if c else None
                        if c:diff.append(contrast)
                        days.append({'ba':ba,'window':window,'weekday_rule':rule,'caliper_pct':round(cal*100),
                                     'episode_id':x['episode'],'event_date':x['date'].isoformat(),'candidate_count':counts[i],
                                     'status':status,'control_date':c['date'].isoformat() if c else '',
                                     'ape_difference_pp':contrast if contrast is not None else ''})
                    none=counts.count(0);competition=len(ev)-len(matches)-none
                    assert len(ev)==len(matches)+none+competition
                    summary.append({'ba':ba,'window':window,'weekday_rule':rule,'caliper_pct':round(cal*100),
                                    'original_event_days':len(ev),'matched_days':len(matches),
                                    'no_candidate':none,'control_competition':competition,
                                    'full_matched_episodes':sum(all(v=='matched' for v in ss) for ss in eps.values()),
                                    'matched_day_ape_contrast_pp':sum(diff)/len(diff) if diff else ''})
    return summary,days

def write(path,rows):
    with Path(path).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('events_csv',type=Path);p.add_argument('controls_csv',type=Path);p.add_argument('output_dir',type=Path)
    a=p.parse_args()
    if a.output_dir.exists():p.error('output already exists')
    summary,days=analyze(read(a.events_csv,'event'),read(a.controls_csv,'control'))
    a.output_dir.mkdir(parents=True);write(a.output_dir/'summary.csv',summary);write(a.output_dir/'event_days.csv',days)
    (a.output_dir/'method.json').write_text(json.dumps({'years':{'events':2024,'controls':2023},'controls_no_reuse':True,'calipers':[5,10,20],'source':'requires preverified + quality-screened source data','interpretation':'retrospective P95 matching support, not causal'},indent=2)+'\n')
if __name__=='__main__':main()
