"""Locked exploratory rolling regression experiment. No source refresh/deployment."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplconfig'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

parser=argparse.ArgumentParser()
parser.add_argument('--spec',default='model_experiment_spec_v2.json')
parser.add_argument('--output-directory',default='panel_experiment_v2')
args=parser.parse_args()
SPEC_PATH=ROOT/args.spec
OUT=ROOT/'output'/args.output_directory
OUT.mkdir(parents=True,exist_ok=True)
SPEC=json.loads(SPEC_PATH.read_text())
MANIFEST=json.loads((ROOT/'output/model_panel/panel_manifest.json').read_text())
GROUPS=MANIFEST['features']
Y='target_rate_per1000_2021_renters'
BASELINES={'latest_available':'filing_history_1','trailing_mean_3':'filing_history_mean_3',
           'trailing_mean_6':'filing_history_mean_6','seasonal_naive':'seasonal_naive_rate'}
FIT_AUDIT=[]
COEFFICIENTS=[]

def load_panel(directory):
    p=pd.read_csv(ROOT/'output'/directory/'candidate_tract_month_panel.csv',dtype={'GEOID':str})
    p['origin_date']=pd.to_datetime(p.forecast_origin)
    p['label_date']=pd.to_datetime(p.label_assumed_available_at)
    return p[p.eligible_common_comparison].copy()

def run(p,start,end,model_id,kind='baseline',group=None,alpha=None,scenario='primary',audit=True):
    frames=[]
    dates=sorted(p.loc[p.target_month.between(start,end),'target_month'].unique())
    for month in dates:
        test=p[p.target_month.eq(month)].copy()
        origin=test.origin_date.iloc[0]
        train=p[(p.label_date<=origin)&(p.origin_date<origin)&(p.target_month>=SPEC['training_start'])]
        assert len(train)>=32*12 and not train.empty
        assert train.label_date.max()<=origin and train.origin_date.max()<origin
        if kind=='baseline':
            raw=test[BASELINES[model_id]].to_numpy()
        else:
            features=GROUPS[group]
            estimator=LinearRegression() if kind=='ols' else Ridge(alpha=alpha)
            model=make_pipeline(StandardScaler(),estimator)
            model.fit(train[features],train[Y])
            raw=model.predict(test[features])
            if audit and month==dates[-1]:
                for name,value in zip(features,model[-1].coef_):
                    COEFFICIENTS.append({'scenario':scenario,'model':model_id,'forecast_month':month,
                        'feature':name,'coefficient_per_training_sd':float(value)})
        assert np.isfinite(raw).all()
        frame=test[['GEOID','target_month','forecast_origin','target_filings',Y,'renter_households','flag_high_denominator_uncertainty']].copy()
        frame['raw_prediction']=raw
        frame['prediction']=np.maximum(raw,0)
        frame['model']=model_id
        frame['scenario']=scenario
        frame['training_rows']=len(train)
        frames.append(frame)
        if audit:
            FIT_AUDIT.append({'scenario':scenario,'model':model_id,'target_month':month,
                'forecast_origin':str(origin.date()),'training_rows':len(train),
                'latest_training_target':train.target_month.max(),
                'latest_training_label_available':str(train.label_date.max().date()),
                'group':group,'kind':kind,'alpha':alpha})
    return pd.concat(frames,ignore_index=True)

def score(d):
    error=d.prediction-d[Y]
    raw=d.raw_prediction-d[Y]
    count_prediction=d.prediction*d.renter_households/1000
    return {'rows':len(d),'months':int(d.target_month.nunique()),
        'MAE_rate':float(np.abs(error).mean()),'RMSE_rate':float(np.sqrt(np.mean(error**2))),
        'renter_weighted_MAE_rate':float(np.average(np.abs(error),weights=d.renter_households)),
        'MAE_count':float(np.abs(count_prediction-d.target_filings).mean()),
        'raw_negative_predictions':int(d.raw_prediction.lt(0).sum()),
        'MAE_raw_unclipped_rate':float(np.abs(raw).mean())}

def metrics(predictions,split):
    return pd.DataFrame([{'split':split,'model':name,**score(g)} for name,g in predictions.groupby('model')])

primary=load_panel('model_panel')
validation_labels=primary[primary.target_month.between(SPEC['validation_start'],SPEC['validation_end'])].label_date
assert validation_labels.max()<=pd.Timestamp(SPEC['evaluation_start']+'-01'), 'Validation-selection labels not yet available at evaluation start'
validation=[]
settings={}
for name in BASELINES:
    settings[name]={'kind':'baseline'}
    validation.append(run(primary,SPEC['validation_start'],SPEC['validation_end'],name))
for group in SPEC['groups']:
    name='ols_'+group
    settings[name]={'kind':'ols','group':group}
    validation.append(run(primary,SPEC['validation_start'],SPEC['validation_end'],name,**settings[name]))
    for alpha in SPEC['ridge_alpha_candidates']:
        name=f'ridge_{group}_alpha{alpha:g}'
        settings[name]={'kind':'ridge','group':group,'alpha':alpha}
        validation.append(run(primary,SPEC['validation_start'],SPEC['validation_end'],name,**settings[name]))
validation=pd.concat(validation,ignore_index=True)
vm=metrics(validation,'validation')
vm.to_csv(OUT/'validation_grid_metrics.csv',index=False)
validation.to_csv(OUT/'validation_grid_predictions.csv',index=False)
selected_names=list(BASELINES)
for group in SPEC['groups']:
    selected_names.append('ols_'+group)
    candidates=vm[vm.model.str.startswith('ridge_'+group+'_alpha')]
    selected_names.append(candidates.sort_values(['MAE_rate','model']).iloc[0].model)
selected_baseline=vm[vm.model.isin(BASELINES)].sort_values(['MAE_rate','model']).iloc[0].model
selected_learned=vm[~vm.model.isin(BASELINES)].sort_values(['MAE_rate','model']).iloc[0].model
selection={'selected_baseline':selected_baseline,'selected_learned':selected_learned,
    'evaluation_candidates':{name:settings[name] for name in selected_names},
    'selection_basis':'July-December 2024 validation MAE only; locked before evaluation',
    'spec_sha256':hashlib.sha256(SPEC_PATH.read_bytes()).hexdigest(),
    'validation_labels_available_at':str(validation_labels.max().date()),
    'evaluation_start':SPEC['evaluation_start']}
# Save selection BEFORE any evaluation-period prediction/scoring.
(OUT/'validation_selection.json').write_text(json.dumps(selection,indent=2))

evaluation=pd.concat([run(primary,SPEC['evaluation_start'],SPEC['evaluation_end'],name,**settings[name])
                       for name in selected_names],ignore_index=True)
evaluation.to_csv(OUT/'evaluation_predictions.csv',index=False)
em=metrics(evaluation,'evaluation').sort_values('MAE_rate')
em.to_csv(OUT/'evaluation_metrics.csv',index=False)
monthly=[]
geographic=[]
for (name,month),g in evaluation.groupby(['model','target_month']):
    monthly.append({'model':name,'target_month':month,**score(g)})
for (name,tract),g in evaluation.groupby(['model','GEOID']):
    geographic.append({'model':name,'GEOID':tract,**score(g)})
pd.DataFrame(monthly).to_csv(OUT/'errors_by_month.csv',index=False)
pd.DataFrame(geographic).to_csv(OUT/'errors_by_tract.csv',index=False)

# Predeclared sensitivity runs: preserve primary validation hyperparameters.
low_uncertainty=primary[~primary.flag_high_denominator_uncertainty]
slower=load_panel('model_panel_slower')
sensitivity=[]
sensitivity_predictions=[]
for scenario,p in [('exclude_uncertain_denominators',low_uncertainty),('slower_reporting',slower)]:
    assert p.loc[p.target_month.between(SPEC['validation_start'],SPEC['validation_end']),'label_date'].max()<=pd.Timestamp(SPEC['evaluation_start']+'-01')
    pred=pd.concat([run(p,SPEC['evaluation_start'],SPEC['evaluation_end'],name,
                        scenario=scenario,**settings[name]) for name in selected_names],ignore_index=True)
    sensitivity_predictions.append(pred)
    keys=pd.MultiIndex.from_frame(pred[['GEOID','target_month']].drop_duplicates())
    baseline_keys=pd.MultiIndex.from_frame(evaluation[['GEOID','target_month']].drop_duplicates())
    common=keys.intersection(baseline_keys)
    for label,data in [('primary_on_matched_keys',evaluation),('sensitivity_on_matched_keys',pred)]:
        keep=pd.MultiIndex.from_frame(data[['GEOID','target_month']]).isin(common)
        for name,g in data[keep].groupby('model'):
            sensitivity.append({'scenario':scenario,'comparison':label,'model':name,**score(g)})
pd.DataFrame(sensitivity).to_csv(OUT/'sensitivity_metrics.csv',index=False)
pd.concat(sensitivity_predictions,ignore_index=True).to_csv(OUT/'sensitivity_predictions.csv',index=False)

# Descriptive paired moving blocks of three consecutive evaluation observations.
pair=evaluation[evaluation.model.isin([selected_baseline,selected_learned])].copy()
pair['abs_error']=np.abs(pair.prediction-pair[Y])
blocks=pair.groupby(['target_month','model']).abs_error.mean().unstack()
differences=(blocks[selected_learned]-blocks[selected_baseline]).to_numpy()
rng=np.random.default_rng(1710)
draws=[]
n=len(differences)
for _ in range(2000):
    starts=rng.integers(0,n,size=int(np.ceil(n/3)))
    indices=np.concatenate([(s+np.arange(3))%n for s in starts])[:n]
    draws.append(differences[indices].mean())
interval={'contrast':'validation-selected learned MAE minus validation-selected baseline MAE',
    'difference_rate':float(differences.mean()),'descriptive_95pct_interval':np.quantile(draws,[.025,.975]).tolist(),
    'method':'Paired circular moving blocks of 3 evaluation observations in time, all tracts kept together; 2000 draws; seed1710. Excluded months make some blocks non-contiguous in calendar time. Exploratory, not confirmatory.'}
(OUT/'selected_comparison_uncertainty.json').write_text(json.dumps(interval,indent=2))
pd.DataFrame(FIT_AUDIT).to_csv(OUT/'training_availability_audit.csv',index=False)
pd.DataFrame(COEFFICIENTS).to_csv(OUT/'standardized_coefficients.csv',index=False)

from render_panel_results import render
render(OUT)

summary={'validation_months':int(vm.months.iloc[0]),'evaluation_months':int(em.months.iloc[0]),
    'evaluation_rows_per_method':int(em.rows.iloc[0]),'selection':selection,'uncertainty':interval,
    'evaluation_metrics':em.to_dict('records'),
    'status':'Exploratory retrospective rolling evaluation on current revised source snapshots; not live deployment'}
(OUT/'experiment_summary.json').write_text(json.dumps(summary,indent=2))
print('VALIDATION-SELECTED',selected_baseline,selected_learned)
print(em.round(4).to_string(index=False))
print(json.dumps(interval,indent=2))
