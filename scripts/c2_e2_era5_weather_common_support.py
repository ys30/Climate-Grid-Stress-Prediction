#!/usr/bin/env python3
"""Source-pinned exploratory E1 ERA5 candidate-weather overlap for E2 actual D/DF.
Historical BA weather geography is UNAPPROVED; no causal/model-ready claim.
"""
import argparse,csv,datetime as dt,gzip,hashlib,io,zipfile,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
WEATHER_SHA='bc226839dbd4ababedfe2b4079cb79f06c3b0dd9d9971f3c98b3d27256eaa504'
MEM='C2_REAL_ERA5_EIA930_2020_2025_ALL_HOURS_GEOGRAPHY_UNAPPROVED.csv.gz'
MEM_SHA='88551b144acfaafb1be1e1a4691cd263101241a3b6def4429c3f099a006419ac'

def read_weather(e1_zip):
    if hashlib.sha256(Path(e1_zip).read_bytes()).hexdigest()!=WEATHER_SHA:raise ValueError('E1 ZIP SHA mismatch')
    with zipfile.ZipFile(e1_zip) as z:blob=z.read(MEM)
    if hashlib.sha256(blob).hexdigest()!=MEM_SHA:raise ValueError('E1 gzip SHA mismatch')
    dat=defaultdict(dict)
    with gzip.open(io.BytesIO(blob),'rt') as stream:
        for r in csv.DictReader(stream):
            if r['year'] not in ('2023','2024'):continue
            if r['geometry_historically_approved']!='False' or r['model_training_eligible']!='False':raise ValueError('unexpected geography flags')
            t=dt.datetime.fromisoformat(r['timestamp_utc_start']);key=(r['ba'],t.date())
            if t.hour in dat[key]:raise ValueError('duplicate hour')
            dat[key][t.hour]=float(r['ERA5_2m_candidate_area_temperature_c'])
    result={}
    for key,hs in dat.items():
        if len(hs)!=24 or set(hs)!=set(range(24)):raise ValueError('ERA5 incomplete date')
        vals=list(hs.values());result[key]=(sum(vals)/24,max(vals))
    return result

def load_inputs(temps,events_csv,controls_csv,bridge_csv):
    events=[];controls=[];valid={}
    with Path(bridge_csv).open(newline='') as f:
        for r in csv.DictReader(f):
            if r['api_df_pair_complete']=='True':valid[(r['ba'],dt.date.fromisoformat(r['date_utc']))]=r
    with Path(events_csv).open(newline='') as f:
        for r in csv.DictReader(f):
            ba=r['ba'];day=dt.date.fromisoformat(r['date_utc']);key=(ba,day)
            if key not in valid:raise ValueError('event missing official API full D/DF date')
            t,tmax=temps[key]
            if abs(t-float(valid[key]['candidate_era5_tmean_c']))>1e-8:raise ValueError('ERA5 mismatch against API-weather bridge')
            events.append({'ba':ba,'day':day,'episode':r['episode_id'],'load':float(r['peak_mw']),'ape':float(r['ape_pct']),'t':t,'tmax':tmax})
    with Path(controls_csv).open(newline='') as f:
        for r in csv.DictReader(f):
            ba=r['ba'];day=dt.date.fromisoformat(r['date_utc']);t,tmax=temps[(ba,day)]
            controls.append({'ba':ba,'day':day,'episode':'','load':float(r['peak_mw']),'ape':float(r['ape_pct']),'t':t,'tmax':tmax})
    return events,controls

def matching(events,controls,month_window,weather_caliper,temperature_key='t'):
    n=len(events);m=len(controls)
    cost=np.full((n,m+n),1e6);counts=[]
    for i,e in enumerate(events):
        num=0
        for j,c in enumerate(controls):
            peak_gap=abs(c['load']/e['load']-1)
            if peak_gap>.10+1e-12:continue
            if month_window=='same_month' and e['day'].month!=c['day'].month:continue
            if month_window=='adjacent_month' and min((e['day'].month-c['day'].month)%12,(c['day'].month-e['day'].month)%12)>1:continue
            if e['day'].weekday()!=c['day'].weekday():continue
            tgap=abs(e[temperature_key]-c[temperature_key])
            if weather_caliper is not None and tgap>weather_caliper+1e-12:continue
            num+=1;cost[i,j]=peak_gap+.001*tgap/50+1e-9*j+1e-12*i
        counts.append(num);cost[i,m+i]=1000
    row,col=linear_sum_assignment(cost)
    selected={int(i):int(j) for i,j in zip(row,col) if j<m and cost[i,j]<1000}
    if len(set(selected.values()))!=len(selected):raise AssertionError('reused control')
    return counts,selected

def calculate(events,controls):
    summary=[];details=[]
    for ba in ('CISO','AZPS','BPAT'):
        ev=sorted((x for x in events if x['ba']==ba),key=lambda x:x['day'])
        co=sorted((x for x in controls if x['ba']==ba),key=lambda x:x['day'])
        for window in ('same_month','adjacent_month'):
            for var in ('t','tmax'):
                for temp_cal in (None,2,4,6):
                    counts,matches=matching(ev,co,window,temp_cal,var)
                    episodes=defaultdict(list);deltas=[]
                    for i,e in enumerate(ev):
                        m=i in matches;c=co[matches[i]] if m else None
                        status='matched' if m else 'no_candidate' if counts[i]==0 else 'competition'
                        episodes[e['episode']].append(m)
                        details.append({'ba':ba,'month_window':window,'temperature_metric':'mean' if var=='t' else 'max',
                            'temperature_caliper_c':str(temp_cal) if temp_cal is not None else 'none','episode_id':e['episode'],
                            'event_date_utc':e['day'].isoformat(),'event_temp_c':round(e[var],5),
                            'event_peak_mw':e['load'],'candidate_count':counts[i],'status':status,
                            'control_date_utc':c['day'].isoformat() if m else '',
                            'control_temp_c':round(c[var],5) if m else '',
                            'matched_temp_gap_c':round(abs(e[var]-c[var]),5) if m else '',
                            'load_gap_pct':round(abs(c['load']/e['load']-1)*100,5) if m else '',
                            'ape_difference_pp':round(e['ape']-c['ape'],7) if m else ''})
                        if m:deltas.append(e['ape']-c['ape'])
                    no_candidate=counts.count(0)
                    competition=len(ev)-len(matches)-no_candidate
                    if len(matches)+no_candidate+competition!=len(ev):raise AssertionError('cohort not conserved')
                    summary.append({'ba':ba,'month_window':window,'weekday':'exact','peak_caliper_pct':10,
                        'temperature_metric':'mean' if var=='t' else 'max',
                        'temperature_caliper_c':str(temp_cal) if temp_cal is not None else 'none',
                        'original_event_days':len(ev),'matched_days':len(matches),
                        'no_candidate_days':no_candidate,'competition_days':competition,
                        'fully_matched_episodes':sum(all(v) for v in episodes.values()),
                        'matched_day_ape_contrast_pp':round(sum(deltas)/len(deltas),6) if deltas else ''})
    return summary,details

def write_csv(path,rows):
    with Path(path).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('e1_archive',type=Path)
    p.add_argument('verified_events_2024_csv',type=Path)
    p.add_argument('verified_controls_2023_csv',type=Path)
    p.add_argument('verified_api_weather_bridge_2024_csv',type=Path)
    p.add_argument('output_dir',type=Path)
    a=p.parse_args()
    if a.output_dir.exists():p.error('output already exists')
    weather=read_weather(a.e1_archive)
    events,controls=load_inputs(weather,a.verified_events_2024_csv,a.verified_controls_2023_csv,a.verified_api_weather_bridge_2024_csv)
    summary,days=calculate(events,controls)
    a.output_dir.mkdir(parents=True)
    write_csv(a.output_dir/'summary.csv',summary)
    write_csv(a.output_dir/'event_day_candidates.csv',days)
    (a.output_dir/'provenance.json').write_text(json.dumps({
        'source_archive_sha256':WEATHER_SHA,'inner_era5_source_sha256':MEM_SHA,
        'original_event_days':len(events),'eligible_historical_control_days':len(controls),
        'conditions':{'control_year':2023,'event_year':2024,'peak_tolerance_pct':10,'weekday':'exact',
                      'months':['same_month','adjacent_month'],'temperature_caliper_c':[None,2,4,6]},
        'scientific_gate':'Original E1 ERA5 BA geography UNAPPROVED; no causal attribution, no model admission; historical DF issuance vintage unverified.'
    },indent=2)+'\n')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
