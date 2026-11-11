"""Tract error and missed-increase diagnostics, preserving original predictions."""
from pathlib import Path
import hashlib
import json
import os
ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplconfig'))
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score,average_precision_score
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

OUT=ROOT/'output/tract_diagnostics'
OUT.mkdir(parents=True,exist_ok=True)
PRED=ROOT/'output/panel_experiment_v2/evaluation_predictions.csv'
before_hash=hashlib.sha256(PRED.read_bytes()).hexdigest()
sel=json.loads((PRED.parent/'validation_selection.json').read_text())
baseline=sel['selected_baseline'];learned=sel['selected_learned']
d=pd.read_csv(PRED,dtype={'GEOID':str})
p=pd.read_csv(ROOT/'output/model_panel/candidate_tract_month_panel.csv',dtype={'GEOID':str})
context=['GEOID','target_month','filing_history_mean_3','filing_history_1','severe_rent_burden_share','household_poverty_share']
d=d.merge(p[context],on=['GEOID','target_month'],validate='many_to_one')
d['tract_label']=d.GEOID.str[5:9]+'.'+d.GEOID.str[9:]
d['error_rate']=d.prediction-d.target_rate_per1000_2021_renters
d['error_count']=d.error_rate*d.renter_households/1000
d['observed_change_rate']=d.target_rate_per1000_2021_renters-d.filing_history_mean_3
d['predicted_change_rate']=d.prediction-d.filing_history_mean_3
d['observed_change_count']=d.observed_change_rate*d.renter_households/1000
d['predicted_change_count']=d.predicted_change_rate*d.renter_households/1000
d['observed_any_increase']=d.observed_change_rate.gt(1e-9)
d['predicted_any_increase']=d.predicted_change_rate.gt(1e-9)
d['observed_material_increase']=d.observed_change_rate.ge(2-1e-9)&d.observed_change_count.ge(2-1e-9)
d['predicted_material_increase']=d.predicted_change_rate.ge(2-1e-9)&d.predicted_change_count.ge(2-1e-9)
d['missed_material_increase']=d.observed_material_increase&~d.predicted_material_increase

def classification(g,actual,predicted):
    actual=np.asarray(actual,dtype=bool);predicted=np.asarray(predicted,dtype=bool)
    tp=int((actual&predicted).sum());fn=int((actual&~predicted).sum());fp=int((~actual&predicted).sum());tn=int((~actual&~predicted).sum())
    return {'events':tp+fn,'alerts':tp+fp,'true_positive':tp,'missed_events':fn,'false_alerts':fp,'true_negative':tn,
        'recall':tp/(tp+fn) if tp+fn else None,'precision':tp/(tp+fp) if tp+fp else None,
        'direction_accuracy':(tp+tn)/len(g),'false_positive_rate':fp/(fp+tn) if fp+tn else None}

tract=[]
for (model,geoid),g in d.groupby(['model','GEOID']):
    tract.append({'model':model,'GEOID':geoid,'tract_label':g.tract_label.iloc[0],'months':len(g),
        'renter_households':float(g.renter_households.iloc[0]),
        'high_denominator_uncertainty':bool(g.flag_high_denominator_uncertainty.iloc[0]),
        'observed_total_cases':float(g.target_filings.sum()),'mean_observed_rate':float(g.target_rate_per1000_2021_renters.mean()),
        'MAE_rate':float(g.error_rate.abs().mean()),'mean_signed_rate_error':float(g.error_rate.mean()),
        'sum_absolute_rate_error':float(g.error_rate.abs().sum()),
        'MAE_count':float(g.error_count.abs().mean()),'sum_absolute_count_error':float(g.error_count.abs().sum()),
        'mean_signed_count_error':float(g.error_count.mean()),
        'overpredicted_months':int(g.error_rate.gt(1e-9).sum()),
        'material_increases':int(g.observed_material_increase.sum()),'missed_material_increases':int(g.missed_material_increase.sum())})
tract=pd.DataFrame(tract)
tract.to_csv(OUT/'errors_by_tract_all_methods.csv',index=False)
fields=['GEOID','tract_label','renter_households','high_denominator_uncertainty','observed_total_cases','mean_observed_rate']
contrast=tract[tract.model.eq(learned)][fields+['MAE_rate','MAE_count','mean_signed_rate_error','missed_material_increases']].merge(
    tract[tract.model.eq(baseline)][['GEOID','MAE_rate','MAE_count','mean_signed_rate_error','missed_material_increases']],
    on='GEOID',suffixes=('_regression','_baseline'),validate='one_to_one')
contrast['MAE_rate_regression_minus_baseline']=contrast.MAE_rate_regression-contrast.MAE_rate_baseline
contrast['MAE_count_regression_minus_baseline']=contrast.MAE_count_regression-contrast.MAE_count_baseline
contrast.sort_values('MAE_rate_regression_minus_baseline').to_csv(OUT/'tract_baseline_regression_comparison.csv',index=False)

events=[];thresholds=[]
for model,g in d.groupby('model'):
    events.append({'model':model,'definition':'any increase above available 3-month mean',**classification(g,g.observed_any_increase,g.predicted_any_increase)})
    events.append({'model':model,'definition':'illustrative material increase: 2 rate units AND 2 cases',**classification(g,g.observed_material_increase,g.predicted_material_increase)})
    events.append({'model':model,'definition':'any upward forecast as a weak warning of material increase',**classification(g,g.observed_material_increase,g.predicted_any_increase)})
    for r in [1,2,4]:
        for c in [1,2,4]:
            actual=g.observed_change_rate.ge(r-1e-9)&g.observed_change_count.ge(c-1e-9)
            predicted=g.predicted_change_rate.ge(r-1e-9)&g.predicted_change_count.ge(c-1e-9)
            thresholds.append({'model':model,'minimum_rate_increase':r,'minimum_case_increase':c,**classification(g,actual,predicted)})
pd.DataFrame(events).to_csv(OUT/'increase_detection_all_methods.csv',index=False)
ranking=[]
for model,g in d.groupby('model'):
    ranking.append({'model':model,'material_event_prevalence':float(g.observed_material_increase.mean()),
        'ROC_AUC_change_score':float(roc_auc_score(g.observed_material_increase,g.predicted_change_rate)),
        'average_precision_change_score':float(average_precision_score(g.observed_material_increase,g.predicted_change_rate))})
pd.DataFrame(ranking).to_csv(OUT/'material_increase_ranking.csv',index=False)
pd.DataFrame(thresholds).to_csv(OUT/'threshold_sensitivity.csv',index=False)
d[d.model.isin([baseline,learned])].to_csv(OUT/'tract_month_diagnostic_values.csv',index=False)
misses=d[d.model.eq(learned)&d.missed_material_increase].sort_values('observed_change_count',ascending=False)
misses[['GEOID','tract_label','target_month','target_filings','renter_households','filing_history_mean_3','prediction',
        'observed_change_rate','predicted_change_rate','observed_change_count','predicted_change_count','error_count']].to_csv(OUT/'regression_missed_material_increases.csv',index=False)

for model in [baseline,learned]:
    g=tract[tract.model.eq(model)]
    for metric in ['rate','count']:
        ranked=g.sort_values(f'sum_absolute_{metric}_error',ascending=False).copy()
        ranked['error_share']=ranked[f'sum_absolute_{metric}_error']/ranked[f'sum_absolute_{metric}_error'].sum()
        ranked['cumulative_error_share']=ranked.error_share.cumsum()
        ranked.to_csv(OUT/f'{model}_{metric}_error_concentration.csv',index=False)

primary=d[d.model.isin([baseline,learned])].copy()
# Four pre-specified absolute history bands; not tuned quantiles of outcomes.
primary['prior_rate_band']=pd.cut(primary.filing_history_mean_3,bins=[-np.inf,1,3,6,np.inf],labels=['<=1','1-3','3-6','>6'])
bands=[]
for (model,band),g in primary.groupby(['model','prior_rate_band'],observed=True):
    bands.append({'model':model,'prior_available_rate_band':str(band),'rows':len(g),
        'MAE_rate':float(g.error_rate.abs().mean()),'mean_signed_rate_error':float(g.error_rate.mean()),
        **classification(g,g.observed_material_increase,g.predicted_material_increase)})
pd.DataFrame(bands).to_csv(OUT/'errors_by_prior_filing_level.csv',index=False)

lg=tract[tract.model.eq(learned)]
summary={'status':'Exploratory diagnostics only; predictions unchanged; no calibration/model tuning',
    'rows_per_method':int(d.groupby('model').size().iloc[0]),'tracts':int(d.GEOID.nunique()),'months':int(d.target_month.nunique()),
    'regression_better_rate_MAE_tracts':int(contrast.MAE_rate_regression_minus_baseline.lt(-1e-9).sum()),
    'regression_better_count_MAE_tracts':int(contrast.MAE_count_regression_minus_baseline.lt(-1e-9).sum()),
    'regression_top5_rate_error_share':float(lg.nlargest(5,'sum_absolute_rate_error').sum_absolute_rate_error.sum()/lg.sum_absolute_rate_error.sum()),
    'regression_top5_count_error_share':float(lg.nlargest(5,'sum_absolute_count_error').sum_absolute_count_error.sum()/lg.sum_absolute_count_error.sum()),
    'regression_denominator_uncertain_rate_error_share':float(lg[lg.high_denominator_uncertainty].sum_absolute_rate_error.sum()/lg.sum_absolute_rate_error.sum()),
    'selected_methods':{'baseline':baseline,'regression':learned},
    'selected_event_metrics':[r for r in events if r['model'] in [baseline,learned]],
    'selected_ranking_metrics':[r for r in ranking if r['model'] in [baseline,learned]],
    'source_prediction_sha256':before_hash}
(OUT/'diagnostic_summary.json').write_text(json.dumps(summary,indent=2))

fig,axes=plt.subplots(1,2,figsize=(13,7),layout='constrained')
worst=lg.nlargest(10,'MAE_rate').sort_values('MAE_rate')
axes[0].barh(worst.tract_label,worst.MAE_rate,color='#397b99')
axes[0].set(title='Ten largest regression rate errors',xlabel='MAE: cases per 1,000 estimated 2021 renters',ylabel='Census tract (not neighborhood name)')
rank=contrast.sort_values('MAE_rate_regression_minus_baseline')
axes[1].barh(rank.tract_label,rank.MAE_rate_regression_minus_baseline,color=np.where(rank.MAE_rate_regression_minus_baseline<0,'#397b99','#c36a45'))
axes[1].axvline(0,color='#444',linewidth=.8)
axes[1].set(title='Regression minus baseline MAE by tract',xlabel='Negative: regression better | Positive: baseline better')
axes[1].tick_params(axis='y',labelsize=8)
fig.savefig(OUT/'tract_error_patterns.png',dpi=160);plt.close(fig)

# Examples selected transparently for diagnostic display, not a performance test:
# largest count increase missed, highest rate MAE, largest MAE improvement,
# largest deterioration. Deduplicate and keep at most four.
examples=[]
if len(misses):examples.append(misses.iloc[0].GEOID)
examples += [lg.nlargest(1,'MAE_rate').iloc[0].GEOID,contrast.nsmallest(1,'MAE_rate_regression_minus_baseline').iloc[0].GEOID,contrast.nlargest(1,'MAE_rate_regression_minus_baseline').iloc[0].GEOID]
examples += contrast.nlargest(4,'MAE_rate_regression_minus_baseline').GEOID.tolist()
examples=list(dict.fromkeys(examples))[:4]
counts=pd.read_csv(ROOT/'output/data_access_audit/new_haven_tract_month_counts.csv',dtype={'GEOID':str})
counts['date']=pd.to_datetime(counts.month)
fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
fig.suptitle('Diagnostic examples | March 2025–September 2026 | forecasts unchanged',fontsize=13)
for ax,geoid in zip(axes.flat,examples):
    actual=counts[counts.GEOID.eq(geoid)&counts.date.between('2025-03-01','2026-09-01')]
    denom=float(lg.loc[lg.GEOID.eq(geoid),'renter_households'].iloc[0])
    ax.plot(actual.date,1000*actual.filings_2020/denom,label='Observed',color='#263e50',marker='.')
    for model,label,color in [(baseline,'Six-month baseline','#9a7b23'),(learned,'Uncorrected regression','#397b99')]:
        g=primary[primary.GEOID.eq(geoid)&primary.model.eq(model)].set_index('target_month').reindex(pd.period_range('2025-03','2026-09',freq='M').astype(str))
        # Reindex ensures omitted forecast months appear as gaps, never bridged.
        ax.plot(pd.to_datetime(g.index),g.prediction,label=label,color=color,marker='.',linestyle='--')
    code=geoid[5:9]+'.'+geoid[9:]
    ax.set(title=f'Tract {code} | {int(denom):,} estimated renters',ylabel='Filing rate per 1,000 renters')
    locator=mdates.AutoDateLocator(minticks=3,maxticks=5)
    ax.xaxis.set_major_locator(locator);ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
for ax in list(axes.flat)[len(examples):]:ax.set_axis_off()
axes.flat[0].legend(fontsize=8)
fig.savefig(OUT/'diagnostic_tract_trajectories.png',dpi=160);plt.close(fig)
assert hashlib.sha256(PRED.read_bytes()).hexdigest()==before_hash
print(json.dumps(summary,indent=2))
print('Largest rate-error tracts:')
print(lg.nlargest(5,'MAE_rate')[['tract_label','renter_households','MAE_rate','MAE_count','mean_signed_rate_error','high_denominator_uncertainty']].round(3).to_string(index=False))
print('Largest missed count increases:')
print(misses[['tract_label','target_month','target_filings','observed_change_count','predicted_change_count']].head(5).round(2).to_string(index=False))
