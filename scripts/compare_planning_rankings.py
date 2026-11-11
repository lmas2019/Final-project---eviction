"""Compare planning shortlists on immutable saved forecasts, without fitting."""
from pathlib import Path
import hashlib
import json
import os
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplconfig'))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT=ROOT/'output/planning_rankings';OUT.mkdir(parents=True,exist_ok=True)
INPUTS=['planning_rankings_spec.json','output/panel_experiment_v2/evaluation_predictions.csv','output/panel_experiment_v2/validation_selection.json','output/model_panel/candidate_tract_month_panel.csv','output/three_month_experiment/evaluation_predictions.csv','output/three_month_experiment/selection.json','output/three_month_experiment/candidate_panel.csv']
hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in INPUTS}
def load(p):return pd.read_csv(ROOT/p,dtype={'GEOID':str})
panel=load(INPUTS[3])
sizes=panel[['GEOID','renter_households']].drop_duplicates().sort_values(['renter_households','GEOID'])
assert len(sizes)==32 and not sizes.GEOID.duplicated().any()
sizes['size_group']=np.repeat(['Q1_smallest','Q2','Q3','Q4_largest'],8)
summary=[];monthly=[];selections=[];size_rows=[];overlaps=[];sensitivity=[];onsets=[]

def ratio(a,b):return float(a/b) if b else None
def prepare(h):
    if h==1:
        d=load(INPUTS[1]);selection=json.loads((ROOT/INPUTS[2]).read_text());p=panel.copy()
        d=d.rename(columns={'target_filings':'actual_count','target_rate_per1000_2021_renters':'actual_rate'})
    else:
        d=load(INPUTS[4]);selection=json.loads((ROOT/INPUTS[5]).read_text());p=load(INPUTS[6])
        d=d.rename(columns={'three_month_cases':'actual_count','three_month_rate':'actual_rate'})
    models=[selection['selected_baseline'],selection['selected_learned']]
    d=d[d.model.isin(models)].copy()
    assert not d.duplicated(['GEOID','target_month','model']).any()
    a=d[d.model.eq(models[0])].drop(columns=['prediction','raw_prediction','model','expected_cases'],errors='ignore')
    b=d[d.model.eq(models[1])][['GEOID','target_month','prediction']].rename(columns={'prediction':'regression_rate'})
    a=a.merge(b,on=['GEOID','target_month'],validate='one_to_one')
    a=a.merge(d[d.model.eq(models[0])][['GEOID','target_month','prediction']].rename(columns={'prediction':'baseline_rate'}),on=['GEOID','target_month'],validate='one_to_one')
    context=p[['GEOID','target_month','filing_history_mean_3','filing_history_mean_6']].copy()
    a=a.merge(context,on=['GEOID','target_month'],validate='one_to_one').merge(sizes[['GEOID','size_group']],on='GEOID',validate='many_to_one')
    a['historical_rate']=h*a.filing_history_mean_3
    a['recent_change_rate']=h*(2*a.filing_history_mean_3-2*a.filing_history_mean_6)
    for method in ['regression','baseline']:
        a[f'{method}_increase_rate']=a[f'{method}_rate']-a.historical_rate
    for method in ['historical','regression','baseline','recent_change','regression_increase','baseline_increase']:
        a[f'{method}_count']=a[f'{method}_rate']*a.renter_households/1000
    a['observed_increase_rate']=a.actual_rate-a.historical_rate
    a['observed_increase_count']=a.actual_count-a.historical_count
    a['actual_excess_count']=a.observed_increase_count.clip(lower=0)
    a['event']=a.observed_increase_rate.ge(2*h-1e-9)&a.observed_increase_count.ge(2*h-1e-9)
    a['predicted_event']=a.regression_increase_rate.ge(2*h-1e-9)&a.regression_increase_count.ge(2*h-1e-9)
    a['horizon_months']=h
    a['tract_label']=a.GEOID.str[5:9]+'.'+a.GEOID.str[9:]
    if h==1:
        p=p.sort_values(['GEOID','target_month']).copy()
        p['event_full']=(p.target_rate_per1000_2021_renters-p.filing_history_mean_3).ge(2-1e-9)&((p.target_rate_per1000_2021_renters-p.filing_history_mean_3)*p.renter_households/1000).ge(2-1e-9)
        previous=p[['GEOID','target_month','event_full']].copy()
        previous['target_month']=(pd.PeriodIndex(previous.target_month,freq='M')+1).astype(str)
        previous=previous.rename(columns={'event_full':'previous_event'})
        a=a.merge(previous,on=['GEOID','target_month'],how='left',validate='one_to_one')
        a['onset']=a.event&a.previous_event.eq(False)
        a['onset_known']=a.previous_event.notna()
    else:
        a['onset']=False;a['onset_known']=False
    assert not a.isna()[['actual_count','actual_rate','historical_rate','regression_rate','baseline_rate','recent_change_rate']].any().any()
    assert a.groupby('target_month').size().eq(32).all()
    return a

STRATEGIES={
 'historical_count':'historical_count','historical_rate':'historical_rate',
 'regression_count':'regression_count','regression_rate':'regression_rate',
 'regression_increase_count':'regression_increase_count','regression_increase_rate':'regression_increase_rate',
 'baseline_count':'baseline_count','baseline_rate':'baseline_rate',
 'baseline_increase_count':'baseline_increase_count','baseline_increase_rate':'baseline_increase_rate',
 'recent_change_count':'recent_change_count','recent_change_rate':'recent_change_rate',
 'regression_positive_alerts':'regression_increase_rate',
 'regression_material_alerts':'regression_increase_rate',
}

def choose(g,strategy,k):
    score=STRATEGIES[strategy]
    candidates=g
    if strategy=='regression_positive_alerts':candidates=g[g.regression_increase_rate.gt(1e-9)]
    if strategy=='regression_material_alerts':candidates=g[g.predicted_event]
    ranked=candidates.sort_values([score,'GEOID'],ascending=[False,True])
    selected=ranked.head(k)
    boundary_tie=0
    if len(selected)==k and len(ranked)>k:
        boundary=selected[score].iloc[-1]
        if abs(ranked[score].iloc[k]-boundary)<=1e-9:boundary_tie=int(np.isclose(ranked[score],boundary,atol=1e-9,rtol=0).sum())
    return selected,boundary_tie

all_values=[]
for h in [1,3]:
    a=prepare(h);all_values.append(a)
    a.to_csv(OUT/f'comparison_values_{h}month.csv',index=False)
    for scenario,universe in [('primary',a),('exclude_uncertain',a[~a.flag_high_denominator_uncertainty])]:
        for k in [3,5]:
            for strategy in STRATEGIES:
                local=[];chosen=[];ties=0;transitions=[];prev=None;prevdate=None
                for origin,g in universe.groupby('target_month',sort=True):
                    s,tie=choose(g,strategy,k);ids=set(s.GEOID);ties+=bool(tie)
                    row={'horizon_months':h,'scenario':scenario,'capacity':k,'strategy':strategy,'target_month':origin,'selected':len(s),'true_events_selected':int(s.event.sum()),'all_events':int(g.event.sum()),'onsets_selected':int(s.onset.sum()),'all_onsets':int(g.onset.sum()),'actual_cases_selected':float(s.actual_count.sum()),'all_actual_cases':float(g.actual_count.sum()),'excess_selected':float(s.actual_excess_count.sum()),'all_excess':float(g.actual_excess_count.sum()),'boundary_tie_size':tie,'smallest_tracts_selected':int(s.size_group.eq('Q1_smallest').sum())}
                    row.update(case_capture=ratio(row['actual_cases_selected'],row['all_actual_cases']),event_precision=ratio(row['true_events_selected'],len(s)),event_recall=ratio(row['true_events_selected'],row['all_events']))
                    local.append(row);monthly.append(row)
                    date=pd.Period(origin,freq='M')
                    if prev is not None and date-prevdate==pd.offsets.MonthEnd(1):
                        transitions.append(ratio(len(ids&prev),len(ids|prev)) if ids|prev else None)
                    prev=ids;prevdate=date
                    for _,r in s.iterrows():
                        selected={'horizon_months':h,'scenario':scenario,'capacity':k,'strategy':strategy,'target_month':origin,'GEOID':r.GEOID,'tract_label':r.tract_label,'size_group':r.size_group,'renter_households':r.renter_households,'actual_count':r.actual_count,'actual_event':bool(r.event),'event_onset':bool(r.onset),'score':r[STRATEGIES[strategy]],'positive_score':bool(r[STRATEGIES[strategy]]>1e-9)}
                        selections.append(selected);chosen.append(selected)
                l=pd.DataFrame(local);c=pd.DataFrame(chosen)
                selected_count=int(l.selected.sum());tp=int(l.true_events_selected.sum());events=int(l.all_events.sum())
                row={'horizon_months':h,'scenario':scenario,'capacity':k,'strategy':strategy,'origins':len(l),'eligible_tracts':universe.GEOID.nunique(),'selected_slots':selected_count,'case_capture':ratio(l.actual_cases_selected.sum(),l.all_actual_cases.sum()),'event_precision':ratio(tp,selected_count),'event_recall':ratio(tp,events),'events_selected':tp,'events_total':events,'false_selections':selected_count-tp,'onset_recall':ratio(l.onsets_selected.sum(),l.all_onsets.sum()) if h==1 else None,'onsets_selected':int(l.onsets_selected.sum()) if h==1 else None,'onsets_total':int(l.all_onsets.sum()) if h==1 else None,'excess_capture':ratio(l.excess_selected.sum(),l.all_excess.sum()),'unique_tracts':int(c.GEOID.nunique()) if len(c) else 0,'top_tract_slot_fraction':float(c.GEOID.value_counts().max()/selected_count) if len(c) else None,'smallest_group_slot_share':ratio(l.smallest_tracts_selected.sum(),selected_count),'adjacent_origin_jaccard_mean':float(np.mean([v for v in transitions if v is not None])) if any(v is not None for v in transitions) else None,'adjacent_transitions':len(transitions),'origins_with_boundary_tie':ties,'empty_origins':int(l.selected.eq(0).sum())}
                row['positive_score_slot_share']=float(c.positive_score.mean()) if len(c) else None
                summary.append(row)
                for group,g in universe.groupby('size_group'):
                    cg=c[c.size_group.eq(group)] if len(c) else c
                    size_rows.append({'horizon_months':h,'scenario':scenario,'capacity':k,'strategy':strategy,'size_group':group,'available_tract_origins':len(g),'selected_slots':len(cg),'event_recall':ratio(cg.actual_event.sum() if len(cg) else 0,g.event.sum()),'case_capture':ratio(cg.actual_count.sum() if len(cg) else 0,g.actual_count.sum())})
                # All declared threshold pairs; no post-evaluation selection.
                for threshold in [1,2,4]:
                    all_events=(universe.observed_increase_rate.ge(threshold*h-1e-9)&universe.observed_increase_count.ge(threshold*h-1e-9))
                    if len(c):
                        selected_keys=c[['GEOID','target_month']]
                        z=universe.merge(selected_keys,on=['GEOID','target_month'],validate='one_to_one')
                        selected_events=(z.observed_increase_rate.ge(threshold*h-1e-9)&z.observed_increase_count.ge(threshold*h-1e-9)).sum()
                    else:selected_events=0
                    sensitivity.append({'horizon_months':h,'scenario':scenario,'capacity':k,'strategy':strategy,'threshold_count':threshold*h,'threshold_rate':threshold*h,'events':int(all_events.sum()),'events_selected':int(selected_events),'precision':ratio(selected_events,selected_count),'recall':ratio(selected_events,all_events.sum())})
            # Union is a separate variable-capacity view, not a fixed-k rival.
            for origin,g in universe.groupby('target_month'):
                burden,_=choose(g,'regression_count',k);emerging,_=choose(g,'regression_increase_rate',k)
                b=set(burden.GEOID);e=set(emerging.GEOID);u=g[g.GEOID.isin(b|e)]
                overlaps.append({'horizon_months':h,'scenario':scenario,'capacity_each_list':k,'target_month':origin,'overlap':len(b&e),'union_size':len(b|e),'union_actual_cases':float(u.actual_count.sum()),'all_actual_cases':float(g.actual_count.sum()),'union_events':int(u.event.sum()),'all_events':int(g.event.sum()),'union_case_capture':ratio(u.actual_count.sum(),g.actual_count.sum()),'union_event_recall':ratio(u.event.sum(),g.event.sum())})

summary=pd.DataFrame(summary);monthly=pd.DataFrame(monthly);selections=pd.DataFrame(selections)
summary.to_csv(OUT/'strategy_summary.csv',index=False)
monthly.to_csv(OUT/'strategy_by_origin.csv',index=False)
selections.to_csv(OUT/'selected_tracts.csv',index=False)
pd.DataFrame(size_rows).to_csv(OUT/'tract_size_coverage.csv',index=False)
pd.DataFrame(overlaps).to_csv(OUT/'burden_emerging_overlap.csv',index=False)
pd.DataFrame(sensitivity).to_csv(OUT/'threshold_sensitivity.csv',index=False)
frequency=selections.groupby(['horizon_months','scenario','capacity','strategy','GEOID','tract_label','size_group'],as_index=False).agg(selected_origins=('target_month','size'),actual_events_selected=('actual_event','sum'))
frequency.to_csv(OUT/'selection_frequency.csv',index=False)
# Non-overlapping 3-month origins anchored May 2025, computed from saved choices.
z=monthly[(monthly.horizon_months==3)&(monthly.scenario=='primary')].copy()
z=z[z.target_month.map(lambda x:(pd.Period(x,'M').ordinal-pd.Period('2025-05','M').ordinal)%3==0)]
nonoverlap=[]
for (k,strategy),g in z.groupby(['capacity','strategy']):
    nonoverlap.append({'capacity':k,'strategy':strategy,'origins':len(g),'case_capture':ratio(g.actual_cases_selected.sum(),g.all_actual_cases.sum()),'event_precision':ratio(g.true_events_selected.sum(),g.selected.sum()),'event_recall':ratio(g.true_events_selected.sum(),g.all_events.sum())})
pd.DataFrame(nonoverlap).to_csv(OUT/'three_month_nonoverlap_summary.csv',index=False)

focus=['historical_count','regression_count','regression_rate','regression_increase_count','regression_increase_rate','recent_change_rate']
fig,axes=plt.subplots(1,2,figsize=(13,5),layout='constrained')
for ax,h in zip(axes,[1,3]):
    g=summary[(summary.horizon_months==h)&(summary.scenario=='primary')&(summary.capacity==3)&summary.strategy.isin(focus)].set_index('strategy').reindex(focus)
    y=np.arange(len(g));ax.barh(y-.16,g.case_capture*100,.3,label='Actual filing burden captured',color='#356b91')
    ax.barh(y+.16,g.event_recall*100,.3,label='Material increases captured',color='#c27b38')
    ax.set(yticks=y,yticklabels=[x.replace('_',' ') for x in focus],xlabel='Percent captured',title=f'{h}-month outcome | 3-tract shortlist',xlim=(0,100))
    ax.invert_yaxis()
axes[0].legend(loc='lower right',fontsize=8)
fig.suptitle('Burden and emerging increases are different planning objectives | exploratory')
fig.savefig(OUT/'planning_tradeoffs.png',dpi=160);plt.close(fig)
assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==v for p,v in hashes.items())
assert summary.event_recall.dropna().between(0,1).all() and summary.case_capture.dropna().between(0,1).all()
assert summary.selected_slots.le(summary.capacity*summary.origins).all()
checks={'input_sha256':hashes,'predictions_unchanged':True,'monthly_rows':len(all_values[0]),'three_month_rows':len(all_values[1]),'monthly_material_events':int(all_values[0].event.sum()),'monthly_known_onsets':int(all_values[0].onset.sum()),'monthly_unknown_predecessors':int((~all_values[0].onset_known).sum()),'three_month_material_events':int(all_values[1].event.sum()),'size_groups':sizes.to_dict('records'),'strategies':len(STRATEGIES),'status':'exploratory; no refit, calibration, new input feeds, intervention recommendations or automated allocation'}
(OUT/'checks.json').write_text(json.dumps(checks,indent=2))
print(summary[(summary.scenario=='primary')&(summary.capacity==3)][['horizon_months','strategy','case_capture','event_precision','event_recall','onset_recall','unique_tracts','smallest_group_slot_share','origins_with_boundary_tie','empty_origins']].to_string(index=False))
print('Checks:',{k:v for k,v in checks.items() if k not in ['input_sha256','size_groups']})
