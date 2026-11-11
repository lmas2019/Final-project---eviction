"""Exploratory calibration using only earlier available out-of-sample errors.

Uses the v2 timing-corrected experiment; retains all correction rules and never
selects the reported correction from evaluation scores.
"""
from pathlib import Path
import json
import os
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplconfig'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
SRC=ROOT/'output/panel_experiment_v2'
OUT=ROOT/'output/bias_correction'
OUT.mkdir(exist_ok=True,parents=True)
spec=json.loads((ROOT/'model_experiment_spec_v2.json').read_text())
selection=json.loads((SRC/'validation_selection.json').read_text())
learned=selection['selected_learned'];baseline=selection['selected_baseline']
validation=pd.read_csv(SRC/'validation_grid_predictions.csv',dtype={'GEOID':str})
validation=validation[validation.model.eq(learned)].copy()
evaluation=pd.read_csv(SRC/'evaluation_predictions.csv',dtype={'GEOID':str})
original=evaluation[evaluation.model.eq(learned)].copy()
history=pd.concat([validation,original],ignore_index=True)
assert not history.duplicated(['GEOID','target_month']).any()
history['error']=history.prediction-history.target_rate_per1000_2021_renters
history['label_available_at']=(pd.PeriodIndex(history.target_month,freq='M')+2).to_timestamp()
validation['error']=validation.prediction-validation.target_rate_per1000_2021_renters
fixed={'fixed_mean':float(validation.error.mean()),'fixed_median':float(validation.error.median())}

def past_errors(all_history,month):
    origin=pd.Timestamp(month+'-01')
    allowed=all_history[(all_history.label_available_at<=origin)&(all_history.target_month<month)]
    latest=sorted(allowed.target_month.unique())[-6:]
    selected=allowed[allowed.target_month.isin(latest)]
    assert selected.target_month.nunique()==6
    return selected

frames=[];audit=[]
for rule in ['original','fixed_mean','fixed_median','rolling_mean_6','rolling_median_6']:
    for month,g in original.groupby('target_month'):
        past=past_errors(history,month)
        if rule=='original':offset=0.
        elif rule in fixed:offset=fixed[rule]
        elif rule=='rolling_mean_6':offset=float(past.error.mean())
        else:offset=float(past.error.median())
        if rule in fixed:
            maxdate=pd.Timestamp(selection['validation_labels_available_at'])
        else:maxdate=past.label_available_at.max()
        assert maxdate<=pd.Timestamp(month+'-01')
        corrected=g.copy()
        corrected['prediction']=np.maximum(g.raw_prediction-offset,0)
        corrected['rule']=rule
        corrected['offset_subtracted']=offset
        frames.append(corrected)
        audit.append({'rule':rule,'target_month':month,'offset_subtracted':offset,
            'latest_calibration_label_available':str(maxdate.date()),
            'calibration_months':','.join(sorted(past.target_month.unique())) if rule.startswith('rolling') else '2024-07 through 2024-12'})
corrected=pd.concat(frames,ignore_index=True)
b=evaluation[evaluation.model.eq(baseline)].copy();b['rule']='six_month_baseline';b['offset_subtracted']=0.
all_predictions=pd.concat([corrected,b],ignore_index=True)
all_predictions['error']=all_predictions.prediction-all_predictions.target_rate_per1000_2021_renters
all_predictions['count_error']=all_predictions.error*all_predictions.renter_households/1000
def metrics(g):
    return {'rows':len(g),'MAE_rate':float(g.error.abs().mean()),
        'RMSE_rate':float(np.sqrt(np.mean(g.error**2))),
        'mean_signed_rate_error':float(g.error.mean()),
        'MAE_count':float(g.count_error.abs().mean()),
        'overpredicted_tract_month_fraction':float(g.error.gt(0).mean())}
scores=pd.DataFrame([{'rule':rule,**metrics(g)} for rule,g in all_predictions.groupby('rule')])
scores.to_csv(OUT/'correction_metrics.csv',index=False)
all_predictions.to_csv(OUT/'correction_predictions.csv',index=False)
pd.DataFrame(audit).to_csv(OUT/'calibration_availability_audit.csv',index=False)
monthly=all_predictions.groupby(['rule','target_month']).agg(mean_signed_rate_error=('error','mean'),total_case_error=('count_error','sum')).reset_index()
monthly.to_csv(OUT/'signed_errors_by_month.csv',index=False)
tracts=all_predictions.groupby(['rule','GEOID']).agg(mean_signed_rate_error=('error','mean'),MAE_rate=('error',lambda s:s.abs().mean())).reset_index()
tracts.to_csv(OUT/'signed_errors_by_tract.csv',index=False)

# Meaningful look-ahead check: changing all future/unavailable errors must not
# alter the calibration subset or its offset at the selected forecast origin.
month='2025-09';origin=pd.Timestamp(month+'-01')
perturbed=history.copy()
perturbed.loc[perturbed.label_available_at>origin,'error']=1e9
assert np.isclose(past_errors(history,month).error.mean(),past_errors(perturbed,month).error.mean())
assert all_predictions.groupby('rule').size().nunique()==1
assert all_predictions.prediction.ge(0).all()
summary={'model':learned,'baseline':baseline,'fixed_validation_offsets':fixed,
    'evaluation_start':spec['evaluation_start'],'evaluation_end':spec['evaluation_end'],
    'original_overpredict_months':int(monthly[monthly.rule.eq('original')].mean_signed_rate_error.gt(0).sum()),
    'original_underpredict_months':int(monthly[monthly.rule.eq('original')].mean_signed_rate_error.lt(0).sum()),
    'metrics':scores.to_dict('records'),
    'status':'Exploratory follow-up, not an untouched test or deployed correction. All four correction rules retained.'}
(OUT/'bias_summary.json').write_text(json.dumps(summary,indent=2))

fig,axes=plt.subplots(1,2,figsize=(12,4.8),layout='constrained')
orig=monthly[monthly.rule.eq('original')]
dates=pd.to_datetime(orig.target_month)
axes[0].bar(dates,orig.mean_signed_rate_error,width=20,color=np.where(orig.mean_signed_rate_error>=0,'#cf643f','#397b99'))
axes[0].axhline(0,color='#444',linewidth=.8)
axes[0].set(title='Original regression: direction changes by month',ylabel='Mean forecast minus observed rate')
locator=mdates.AutoDateLocator(minticks=4,maxticks=6)
axes[0].xaxis.set_major_locator(locator);axes[0].xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
display=scores.set_index('rule').reindex(['six_month_baseline','original','fixed_mean','fixed_median','rolling_mean_6','rolling_median_6'])
axes[1].barh(display.index[::-1],display.MAE_rate.iloc[::-1],color='#397b99')
axes[1].set(title='Absolute error after each predefined correction',xlabel='MAE: cases per 1,000 estimated 2021 renters')
fig.savefig(OUT/'bias_diagnostics.png',dpi=160)
plt.close(fig)
print(scores.round(4).to_string(index=False))
print(json.dumps(summary,indent=2))
