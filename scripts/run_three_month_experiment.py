"""Direct three-month total regression, separate from saved monthly forecasts."""
from pathlib import Path
import hashlib
import json
import os
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplconfig'))
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression,Ridge
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

OUT=ROOT/'output/three_month_experiment'
OUT.mkdir(parents=True,exist_ok=True)
SPEC=json.loads((ROOT/'three_month_experiment_spec.json').read_text())
GROUPS=json.loads((ROOT/'output/model_panel/panel_manifest.json').read_text())['features']
raw=pd.read_csv(ROOT/'output/data_access_audit/new_haven_tract_month_counts.csv',dtype={'GEOID':str})
raw['period']=pd.PeriodIndex(raw.month,freq='M')
counts=raw.set_index(['GEOID','period']).filings_2020
audits=[]
Y='three_month_rate'
BASES={'three_times_latest_available_month':'baseline_latest',
       'three_times_trailing_mean_3':'baseline_mean3','three_times_trailing_mean_6':'baseline_mean6',
       'same_three_calendar_months_last_year':'baseline_seasonal'}

def build(directory,slower=False):
    p=pd.read_csv(ROOT/'output'/directory/'candidate_tract_month_panel.csv',dtype={'GEOID':str})
    totals=[];seasonal=[];complete=[]
    for _,r in p.iterrows():
        t=pd.Period(r.target_month,freq='M')
        vals=[counts.get((r.GEOID,t+j),np.nan) for j in range(3)]
        old=[counts.get((r.GEOID,t-12+j),np.nan) for j in range(3)]
        complete.append(all(pd.notna(v) for v in vals))
        totals.append(sum(vals) if complete[-1] else np.nan)
        seasonal.append(1000*sum(old)/r.renter_households if all(pd.notna(v) for v in old) else np.nan)
    p['outcome_complete']=complete
    p['three_month_cases']=totals
    p[Y]=1000*p.three_month_cases/p.renter_households
    p['baseline_latest']=3*p.filing_history_1
    p['baseline_mean3']=3*p.filing_history_mean_3
    p['baseline_mean6']=3*p.filing_history_mean_6
    p['baseline_seasonal']=seasonal
    periods=pd.PeriodIndex(p.target_month,freq='M')
    p['outcome_end_month']=(periods+2).astype(str)
    p['label_date']=(periods+(5 if slower else 4)).to_timestamp()
    p['origin_date']=pd.to_datetime(p.forecast_origin)
    p.to_csv(OUT/('candidate_panel_slower.csv' if slower else 'candidate_panel.csv'),index=False)
    mask=p.eligible_common_comparison & p.outcome_complete & p[list(BASES.values())].notna().all(axis=1)
    return p[mask].copy()

p=build('model_panel');slower=build('model_panel_slower',True)
for data in [p,slower]:
    val=data[data.target_month.between(SPEC['validation_start'],SPEC['validation_end'])]
    assert val.label_date.max()<=pd.Timestamp(SPEC['evaluation_start']+'-01'), 'Validation results unavailable at selection date'
assert p.target_month.max()=='2026-07'

def run(data,start,end,name,kind='baseline',group=None,alpha=None,scenario='primary'):
    out=[]
    for month in sorted(data.loc[data.target_month.between(start,end),'target_month'].unique()):
        test=data[data.target_month.eq(month)]
        origin=test.origin_date.iloc[0]
        train=data[(data.label_date<=origin)&(data.origin_date<origin)&(data.target_month>=SPEC['training_start'])]
        assert len(train)>=32*12
        assert train.label_date.max()<=origin
        # For a complete outcome, even its last calendar month must precede
        # the fit origin; the additional release buffer enforces a larger gap.
        assert pd.to_datetime(train.outcome_end_month+'-01').max()<origin
        if kind=='baseline':raw_pred=test[BASES[name]].to_numpy()
        else:
            model=make_pipeline(StandardScaler(),LinearRegression() if kind=='ols' else Ridge(alpha=alpha))
            model.fit(train[GROUPS[group]],train[Y])
            raw_pred=model.predict(test[GROUPS[group]])
        f=test[['GEOID','target_month','outcome_end_month','renter_households','three_month_cases',Y,'flag_high_denominator_uncertainty']].copy()
        f['model']=name;f['scenario']=scenario
        f['raw_prediction']=raw_pred;f['prediction']=np.maximum(raw_pred,0)
        f['expected_cases']=f.prediction*f.renter_households/1000
        out.append(f)
        audits.append({'scenario':scenario,'model':name,'forecast_origin':str(origin.date()),
            'training_rows':len(train),'latest_training_start':train.target_month.max(),
            'latest_training_outcome_end':train.outcome_end_month.max(),
            'latest_training_label_available':str(train.label_date.max().date())})
    return pd.concat(out,ignore_index=True)

def score(g):
    error=g.prediction-g[Y]
    return {'rows':len(g),'origins':int(g.target_month.nunique()),'MAE_total_rate':float(error.abs().mean()),
        'RMSE_total_rate':float(np.sqrt(np.mean(error**2))),
        'MAE_total_cases':float(np.abs(g.expected_cases-g.three_month_cases).mean()),
        'renter_weighted_MAE_total_rate':float(np.average(np.abs(error),weights=g.renter_households)),
        'mean_signed_total_rate_error':float(error.mean()),'MAE_per_month_equivalent':float(error.abs().mean()/3),
        'raw_negative_predictions':int(g.raw_prediction.lt(0).sum()),
        'raw_MAE_total_rate':float(np.abs(g.raw_prediction-g[Y]).mean())}

settings={name:{'kind':'baseline'} for name in BASES}
for group in SPEC['feature_groups']:
    settings['ols_'+group]={'kind':'ols','group':group}
    for alpha in SPEC['ridge_alphas']:
        settings[f'ridge_{group}_alpha{alpha:g}']={'kind':'ridge','group':group,'alpha':alpha}
validation=pd.concat([run(p,SPEC['validation_start'],SPEC['validation_end'],name,**kw) for name,kw in settings.items()],ignore_index=True)
vm=pd.DataFrame([{'model':name,**score(g)} for name,g in validation.groupby('model')])
vm.to_csv(OUT/'validation_metrics.csv',index=False)
validation.to_csv(OUT/'validation_predictions.csv',index=False)
names=list(BASES)
for group in SPEC['feature_groups']:
    names.append('ols_'+group)
    candidates=vm[vm.model.str.startswith('ridge_'+group+'_alpha')]
    names.append(candidates.sort_values(['MAE_total_rate','model']).iloc[0].model)
baseline=vm[vm.model.isin(BASES)].sort_values(['MAE_total_rate','model']).iloc[0].model
learned=vm[~vm.model.isin(BASES)].sort_values(['MAE_total_rate','model']).iloc[0].model
selection={'selected_baseline':baseline,'selected_learned':learned,'settings':{n:settings[n] for n in names},
    'basis':'validation MAE only','primary_validation_labels_available':str(p.loc[p.target_month.between(SPEC['validation_start'],SPEC['validation_end']),'label_date'].max().date()),
    'slower_validation_labels_available':str(slower.loc[slower.target_month.between(SPEC['validation_start'],SPEC['validation_end']),'label_date'].max().date()),
    'evaluation_start':SPEC['evaluation_start'],'spec_sha256':hashlib.sha256((ROOT/'three_month_experiment_spec.json').read_bytes()).hexdigest()}
(OUT/'selection.json').write_text(json.dumps(selection,indent=2))
# Selection written before evaluation predictions are made.
evaluation=pd.concat([run(p,SPEC['evaluation_start'],SPEC['evaluation_end'],name,**settings[name]) for name in names],ignore_index=True)
evaluation.to_csv(OUT/'evaluation_predictions.csv',index=False)
em=pd.DataFrame([{'model':name,**score(g)} for name,g in evaluation.groupby('model')]).sort_values('MAE_total_rate')
em.to_csv(OUT/'evaluation_metrics.csv',index=False)
nonoverlap_months=pd.period_range(SPEC['evaluation_start'],SPEC['evaluation_end'],freq='3M').astype(str).tolist()
non=evaluation[evaluation.target_month.isin(nonoverlap_months)]
nm=pd.DataFrame([{'model':name,**score(g)} for name,g in non.groupby('model')])
nm.to_csv(OUT/'nonoverlap_metrics.csv',index=False)
sens=[]
for label,data in [('exclude_uncertain_denominators',p[~p.flag_high_denominator_uncertainty]),('slower_reporting',slower)]:
    results=pd.concat([run(data,SPEC['evaluation_start'],SPEC['evaluation_end'],name,scenario=label,**settings[name]) for name in names],ignore_index=True)
    results.to_csv(OUT/f'{label}_predictions.csv',index=False)
    keys=pd.MultiIndex.from_frame(results[['GEOID','target_month']].drop_duplicates()).intersection(pd.MultiIndex.from_frame(evaluation[['GEOID','target_month']].drop_duplicates()))
    for comparison,d in [('primary_matched',evaluation),('sensitivity_matched',results)]:
        mask=pd.MultiIndex.from_frame(d[['GEOID','target_month']]).isin(keys)
        for name,g in d[mask].groupby('model'):
            sens.append({'scenario':label,'comparison':comparison,'model':name,**score(g)})
pd.DataFrame(sens).to_csv(OUT/'sensitivity_metrics.csv',index=False)
pd.DataFrame(audits).to_csv(OUT/'training_availability_audit.csv',index=False)
bytract=[];bymonth=[]
for (name,tract),g in evaluation.groupby(['model','GEOID']):bytract.append({'model':name,'GEOID':tract,**score(g)})
for (name,month),g in evaluation.groupby(['model','target_month']):bymonth.append({'model':name,'target_month':month,**score(g)})
pd.DataFrame(bytract).to_csv(OUT/'errors_by_tract.csv',index=False)
pd.DataFrame(bymonth).to_csv(OUT/'errors_by_origin.csv',index=False)

fig,axes=plt.subplots(1,2,figsize=(13,5),layout='constrained')
labels=em.model.str.replace('history_structural_dynamic_state','all_groups').str.replace('history_structural_dynamic','structure_dynamics').str.replace('history_structural','structure')
axes[0].barh(labels.iloc[::-1],em.MAE_total_rate.iloc[::-1],color='#397b99')
axes[0].set(title='Three-month total error (overlapping windows)',xlabel='MAE: cases per 1,000 estimated 2021 renters')
origins=pd.DataFrame(bymonth)
for name,label in [(baseline,'Validation-selected baseline'),(learned,'Validation-selected regression')]:
    g=origins[origins.model.eq(name)]
    axes[1].plot(pd.to_datetime(g.target_month),g.MAE_total_rate,marker='.',label=label)
locator=mdates.AutoDateLocator(minticks=3,maxticks=5)
axes[1].xaxis.set_major_locator(locator);axes[1].xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
axes[1].set(title='Error by three-month window start',ylabel='MAE of total rate')
axes[1].legend(fontsize=8)
fig.savefig(OUT/'three_month_comparison.png',dpi=160);plt.close(fig)
summary={'selection':selection,'evaluation_rows_per_method':int(em.rows.iloc[0]),'evaluation_origins':int(em.origins.iloc[0]),
    'evaluation_start':SPEC['evaluation_start'],'last_complete_origin':SPEC['evaluation_end'],
    'last_outcome_month':'2026-09','nonoverlap_origins':nonoverlap_months,
    'selected_evaluation_metrics':em[em.model.isin([baseline,learned])].to_dict('records'),
    'selected_nonoverlap_metrics':nm[nm.model.isin([baseline,learned])].to_dict('records'),
    'status':'Direct three-month-total exploratory regression; no correction, no live forecast, overlapping outcomes'}
(OUT/'summary.json').write_text(json.dumps(summary,indent=2))
print('SELECTED',baseline,learned)
print(em.round(4).to_string(index=False))
print('NONOVERLAP')
print(nm[nm.model.isin([baseline,learned])].round(4).to_string(index=False))
