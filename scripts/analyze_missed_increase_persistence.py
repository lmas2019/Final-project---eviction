"""Describe persistence and delayed warnings for existing missed events."""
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
import matplotlib.dates as mdates

OUT=ROOT/'output/missed_increase_followup'
OUT.mkdir(parents=True,exist_ok=True)
SRC=ROOT/'output/panel_experiment_v2/evaluation_predictions.csv'
digest=hashlib.sha256(SRC.read_bytes()).hexdigest()
d=pd.read_csv(ROOT/'output/tract_diagnostics/tract_month_diagnostic_values.csv',dtype={'GEOID':str,'tract_label':str})
sel=json.loads((SRC.parent/'validation_selection.json').read_text())
names=[sel['selected_learned'],sel['selected_baseline']]
counts=pd.read_csv(ROOT/'output/data_access_audit/new_haven_tract_month_counts.csv',dtype={'GEOID':str})
counts['period']=pd.PeriodIndex(counts.month,freq='M')
observed=counts.set_index(['GEOID','period']).filings_2020
pred=pd.read_csv(SRC,dtype={'GEOID':str})
pred['period']=pd.PeriodIndex(pred.target_month,freq='M')
predictions=pred.set_index(['model','GEOID','period']).prediction

def elevated(value,ref,denom):
    if pd.isna(value):return None
    return bool(value-ref>=2-1e-9 and 1000*(value-ref)/denom>=2-1e-9)

events=[];future=[]
for model in names:
    event_rows=d[d.model.eq(model)&d.observed_material_increase]
    assert len(event_rows)==73
    for _,r in event_rows.iterrows():
        t=pd.Period(r.target_month,freq='M');geoid=r.GEOID
        denom=r.renter_households;ref=r.filing_history_mean_3*denom/1000
        actuals={j:observed.get((geoid,t+j),np.nan) for j in [-1,0,1,2]}
        continuation={j:elevated(actuals[j],ref,denom) for j in [1,2]}
        if any(continuation[j] is None for j in [1,2]):category='incomplete_followup'
        elif continuation[1] and continuation[2]:category='both_following_months'
        elif continuation[1]:category='first_only'
        elif continuation[2]:category='second_only'
        else:category='neither_following_month'
        future_hits=[];future_weak_hits=[];future_opportunities=[];forecast_available=[]
        for j in [1,2]:
            pr=predictions.get((model,geoid,t+j),np.nan)
            pc=pr*denom/1000 if pd.notna(pr) else np.nan
            warning=elevated(pc,ref,denom)
            weak_warning=bool(pc>ref+1e-9) if pd.notna(pc) else None
            future.append({'model':model,'GEOID':geoid,'event_month':str(t),'followup_offset_months':j,
                'followup_month':str(t+j),'actual_cases':actuals[j],
                'frozen_reference_cases':ref,'actual_remains_materially_elevated':continuation[j],
                'forecast_expected_cases':pc,'forecast_available':pd.notna(pr),
                'forecast_crosses_original_threshold':warning,
                'forecast_any_rise_above_original_reference':weak_warning,
                'late_warning_while_still_elevated':bool(warning and continuation[j]) if warning is not None and continuation[j] is not None else None})
            forecast_available.append(pd.notna(pr))
            future_hits.append(bool(warning and continuation[j]) if warning is not None and continuation[j] is not None else False)
            future_weak_hits.append(bool(weak_warning and continuation[j]) if weak_warning is not None and continuation[j] is not None else False)
            future_opportunities.append(bool(pd.notna(pr) and continuation[j]))
        events.append({'model':model,'GEOID':geoid,'tract_label':r.tract_label,'event_month':str(t),
            'renter_households':denom,'frozen_reference_cases':ref,'event_cases':actuals[0],
            'forecast_expected_cases':r.prediction*denom/1000,
            'missed_full_magnitude':bool(r.missed_material_increase),
            'no_directional_warning':not bool(r.predicted_any_increase),
            'reporting_gap_prior_month_already_elevated':elevated(actuals[-1],ref,denom),
            'prior_month_cases':actuals[-1],'next_month_cases':actuals[1],'second_next_month_cases':actuals[2],
            'followup_category':category,'future_forecasts_available':sum(forecast_available),
            'late_warning_still_elevated_any':any(future_hits),
            'late_weak_warning_still_elevated_any':any(future_weak_hits),
            'observable_late_warning_opportunity':any(future_opportunities),
            'both_future_forecasts_observable':all(forecast_available)})
events=pd.DataFrame(events);future=pd.DataFrame(future)
assert not events.duplicated(['model','GEOID','event_month']).any()
events.to_csv(OUT/'event_persistence.csv',index=False)
future.to_csv(OUT/'future_warning_audit.csv',index=False)

summaries=[]
for model,g in events.groupby('model'):
    for scope,subset in [('all_material_events',g),('missed_full_magnitude',g[g.missed_full_magnitude]),('no_directional_warning',g[g.no_directional_warning])]:
        complete=subset[subset.followup_category.ne('incomplete_followup')]
        summaries.append({'model':model,'scope':scope,'event_months':len(subset),'unique_tracts':int(subset.GEOID.nunique()),
            'complete_followup_events':len(complete),'incomplete_followup_events':len(subset)-len(complete),
            'both_following_months':int(complete.followup_category.eq('both_following_months').sum()),
            'first_only':int(complete.followup_category.eq('first_only').sum()),
            'second_only':int(complete.followup_category.eq('second_only').sum()),
            'neither_following_month':int(complete.followup_category.eq('neither_following_month').sum()),
            'prior_month_already_elevated':int(subset.reporting_gap_prior_month_already_elevated.fillna(False).sum()),
            'late_warning_still_elevated_any':int(subset.late_warning_still_elevated_any.sum()),
            'late_weak_warning_still_elevated_any':int(subset.late_weak_warning_still_elevated_any.sum()),
            'observable_late_warning_opportunities':int(subset.observable_late_warning_opportunity.sum()),
            'both_future_forecasts_observable':int(subset.both_future_forecasts_observable.sum())})
summary=pd.DataFrame(summaries)
summary.to_csv(OUT/'persistence_summary.csv',index=False)

# Episode counts use observed event flags from every calendar month, including
# the two months without common forecasts; this avoids splitting episodes just
# because an input was unavailable. These are threshold episodes, not households.
panel=pd.read_csv(ROOT/'output/model_panel/candidate_tract_month_panel.csv',dtype={'GEOID':str})
panel['delta_cases']=(panel.target_rate_per1000_2021_renters-panel.filing_history_mean_3)*panel.renter_households/1000
panel['material']=panel.delta_cases.ge(2-1e-9)&(panel.target_rate_per1000_2021_renters-panel.filing_history_mean_3).ge(2-1e-9)
episode_map={};episode_start={}
for geoid,g in panel.groupby('GEOID'):
    g=g.sort_values('target_month');episode=0;last_event=False
    for _,r in g.iterrows():
        if r.material and not last_event:
            episode+=1
            start=r.target_month
        if r.material:
            episode_map[(geoid,r.target_month)]=f'{geoid}-{episode}'
            episode_start[(geoid,r.target_month)]=start
        last_event=bool(r.material)
events['observed_threshold_episode']=[episode_map[(r.GEOID,r.event_month)] for _,r in events.iterrows()]
events['observed_episode_start_month']=[episode_start[(r.GEOID,r.event_month)] for _,r in events.iterrows()]
events['is_observed_episode_onset']=events.event_month.eq(events.observed_episode_start_month)
events.to_csv(OUT/'event_persistence.csv',index=False)
onsets=[]
for model,g in events.groupby('model'):
    g=g[g.is_observed_episode_onset & g.missed_full_magnitude]
    complete=g[g.followup_category.ne('incomplete_followup')]
    onsets.append({'model':model,'missed_episode_onsets':len(g),'complete_followup_onsets':len(complete),
        'incomplete_followup_onsets':len(g)-len(complete),
        **{category:int(complete.followup_category.eq(category).sum()) for category in ['both_following_months','first_only','second_only','neither_following_month']}})
pd.DataFrame(onsets).to_csv(OUT/'episode_onset_summary.csv',index=False)
info={'status':'Descriptive follow-up only, no corrections or model fit',
    'selected_methods':sel,'prediction_sha256':digest,
    'complete_observation_end':str(counts.period.max()),
    'summaries':summaries,
    'represented_observed_threshold_episodes':int(events.observed_threshold_episode.nunique()),
    'episode_onset_summary':onsets,
    'episode_note':'Consecutive observed event months under moving available reference; includes intervening months without forecasts. May start before study boundary; not unique households.',
    'late_warning_note':'Count of event-month windows with any saved forecast warning while actual remained above original threshold; overlapping windows, not independently caught episodes.'}
(OUT/'followup_summary.json').write_text(json.dumps(info,indent=2))

learned=sel['selected_learned'];g=events[(events.model==learned)&events.missed_full_magnitude]
display=g.followup_category.value_counts().reindex(['neither_following_month','first_only','second_only','both_following_months','incomplete_followup'],fill_value=0)
fig,ax=plt.subplots(figsize=(10,4.6),layout='constrained')
labels=['Neither following month clears threshold','Only next month clears threshold','Only second following month clears threshold','Both following months clear threshold','Follow-up incomplete at data cutoff']
bars=ax.barh(labels,display.values,color=['#397b99','#8caeb9','#8caeb9','#c36a45','#b0b0b0'])
ax.bar_label(bars,padding=4)
ax.set(title='After missed larger increases: does pressure persist?',xlabel='Regression missed-event months (overlapping windows possible)')
ax.set_xlim(0,max(display.max()+4,5));ax.invert_yaxis()
fig.savefig(OUT/'missed_increase_persistence.png',dpi=160);plt.close(fig)

# Representative examples: largest count jump in each complete-followup class.
g=g.assign(jump=g.event_cases-g.frozen_reference_cases)
example_rows=[]
for cat in ['neither_following_month','first_only','second_only','both_following_months']:
    subset=g[g.followup_category.eq(cat)]
    if len(subset):example_rows.append(subset.nlargest(1,'jump').iloc[0])
pd.DataFrame(example_rows).to_csv(OUT/'selected_examples.csv',index=False)
fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
for ax,r in zip(axes.flat,example_rows):
    t=pd.Period(r.event_month,freq='M');ticks=pd.period_range(t-4,t+2,freq='M')
    values=[observed.get((r.GEOID,x),np.nan) for x in ticks]
    forecasts=[predictions.get((learned,r.GEOID,x),np.nan)*r.renter_households/1000 for x in ticks]
    dates=ticks.to_timestamp()
    ax.plot(dates,values,'o-',label='Observed cases',color='#263e50')
    ax.plot(dates,forecasts,'o--',label='Uncorrected regression',color='#397b99')
    threshold=r.frozen_reference_cases+max(2,2*r.renter_households/1000)
    ax.axhline(threshold,color='#9a7b23',linestyle=':',label='Original larger-increase threshold')
    ax.axvline(t.to_timestamp(),color='#777',linewidth=.8)
    ax.set(title=f'{r.tract_label} | {r.event_month} | {r.followup_category.replace("_"," ")}',ylabel='Filing cases')
    locator=mdates.AutoDateLocator(minticks=3,maxticks=5)
    ax.xaxis.set_major_locator(locator);ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
for ax in list(axes.flat)[len(example_rows):]:ax.set_axis_off()
axes.flat[0].legend(fontsize=8)
fig.suptitle('Examples chosen by largest missed jump within each follow-up class',fontsize=12)
fig.savefig(OUT/'followup_examples.png',dpi=160);plt.close(fig)
assert hashlib.sha256(SRC.read_bytes()).hexdigest()==digest
print(summary.to_string(index=False))
print('Represented observed threshold episodes:',info['represented_observed_threshold_episodes'])
print(pd.DataFrame(example_rows)[['tract_label','event_month','event_cases','next_month_cases','second_next_month_cases','followup_category']].to_string(index=False))
