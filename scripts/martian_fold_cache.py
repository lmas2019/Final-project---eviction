"""Array-equivalent vectorized fold assembly, cached for benchmark reuse."""
import json
import pickle
from pathlib import Path
import numpy as np
import pandas as pd
from martian_network import ROOT, MinMax


def load_fold(fold_id='2025-05', gap=1, sensitivity='full_11_labor'):
    cache=ROOT/'output/martian_step4_v1/fold_cache'/sensitivity/f'gap{gap}_{fold_id}.pickle'
    if cache.exists():
        with cache.open('rb') as handle:
            return pickle.load(handle)
    spec=json.loads((ROOT/'martian_architecture_v1_spec.json').read_text())
    out=ROOT/'output/martian_architecture_v1'
    plans=pd.read_csv(out/'walk_forward_fold_plan.csv')
    selection=plans[(plans.fold_id==fold_id)&(plans.paper_gap_months==gap)&(plans.sensitivity==sensitivity)]
    if len(selection)!=1 or gap not in [1,2,3]:
        raise ValueError('Unknown fold/gap')
    plan=selection.iloc[0]
    available=pd.read_csv(out/'sample_availability.csv',dtype={'GEOID':str})
    rows=available[(available.sensitivity==sensitivity)&(available.paper_gap_months==gap)&available.inputs_complete&available.outcome_present]
    known=rows[(rows.origin<fold_id)&(pd.to_datetime(rows.label_assumed_available_at)<=pd.Timestamp(plan.fit_date))]
    vals=plan.validation_origins.split(',')
    splits={'train':known[~known.origin.isin(vals)],'validation':known[known.origin.isin(vals)],
        'test':rows[rows.origin.isin(str(plan.planned_test_origins).split(','))]}
    counts=pd.read_csv(ROOT/'output/county_replication_audit/county_198landtracts_filings_2020jan_2026sep.csv',dtype={'GEOID':str})
    counts['period']=pd.PeriodIndex(pd.to_datetime(counts.month),freq='M')
    lookup=counts.set_index(['GEOID','period']).filings_2020
    registry=pd.read_csv(ROOT/'output/county_replication_audit/county_tract_to_labor_area.csv',dtype={'GEOID':str,'labor_area_code':str}).set_index('GEOID')
    labor_columns=spec['features']['labor_order']
    if sensitivity=='employment_only_10':
        labor_columns=[c for c in labor_columns if c!='metro_unemployment_rate']
    elif sensitivity!='full_11_labor':
        raise ValueError('Unknown sensitivity')
    labor=[]
    for area,path in [('35300','output/martian_inputs/bls_metro_labor_monthly_wide.csv'),('47930','output/county_replication_audit/waterbury_shelton_labor_monthly_wide.csv')]:
        df=pd.read_csv(ROOT/path)
        df['period']=pd.PeriodIndex(df.month,freq='M')
        df['area']=area
        labor.append(df)
    labor=pd.concat(labor).set_index(['area','period'])
    acs={year:pd.read_csv(out/f'code_feature_derivatives_acs{year}.csv',dtype={'GEOID':str}).set_index('GEOID') for year in [2021,2024]}
    batches={}
    for name,frame in splits.items():
        frame=frame.sort_values(['origin','GEOID']).reset_index(drop=True)
        assert len(frame)==int(plan[{'train':'training_rows','validation':'validation_rows','test':'test_rows'}[name]])
        origins=pd.PeriodIndex(frame.origin,freq='M')
        areas=frame.GEOID.map(registry.labor_area_code)
        filings=np.stack([lookup.reindex(pd.MultiIndex.from_arrays([frame.GEOID,origins-i])).to_numpy() for i in range(7,1,-1)],axis=1).astype('float32')[:,:,None]
        labor_values=np.stack([labor.reindex(pd.MultiIndex.from_arrays([areas,origins-i]))[labor_columns].to_numpy() for i in range(8,2,-1)],axis=1).astype('float32')
        static=np.empty((len(frame),8),dtype='float32')
        is_new=origins.to_timestamp()>=pd.Timestamp('2026-01-29')
        for year,mask in [(2021,~is_new),(2024,is_new)]:
            static[mask]=acs[year].reindex(frame.loc[mask,'GEOID'])[spec['features']['acs_order']].to_numpy(dtype='float32')
        y=lookup.reindex(pd.MultiIndex.from_arrays([frame.GEOID,pd.PeriodIndex(frame.target_month,freq='M')])).to_numpy(dtype='float32')[:,None]
        batches[name]={'keys':frame,'x':[filings,labor_values,static],'y':y}
        assert all(np.isfinite(v).all() for v in batches[name]['x']+[y])
    scalers=[MinMax().fit(x) for x in batches['train']['x']]
    target=MinMax().fit(batches['train']['y'])
    for b in batches.values():
        b['scaled_x']=[s.transform(x) for s,x in zip(scalers,b['x'])]
        b['scaled_y']=target.transform(b['y'])
    result=(batches,scalers,target)
    cache.parent.mkdir(parents=True,exist_ok=True)
    # Local trusted cache only; distinct workers may build the same identical fold.
    import os
    temporary=cache.with_suffix(f'.{os.getpid()}.tmp')
    with temporary.open('wb') as handle:
        pickle.dump(result,handle,protocol=pickle.HIGHEST_PROTOCOL)
    temporary.replace(cache)
    return result
