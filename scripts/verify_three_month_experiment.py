"""Independent checks for complete outcomes and three-month label timing."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/three_month_experiment'
spec=json.loads((ROOT/'three_month_experiment_spec.json').read_text())
selection=json.loads((OUT/'selection.json').read_text())
origin=pd.Timestamp(spec['evaluation_start']+'-01')
assert pd.Timestamp(selection['primary_validation_labels_available'])<=origin
assert pd.Timestamp(selection['slower_validation_labels_available'])<=origin
audit=pd.read_csv(OUT/'training_availability_audit.csv',parse_dates=['forecast_origin','latest_training_label_available'])
assert audit.latest_training_label_available.le(audit.forecast_origin).all()
assert pd.to_datetime(audit.latest_training_outcome_end+'-01').lt(audit.forecast_origin).all()
d=pd.read_csv(OUT/'evaluation_predictions.csv',dtype={'GEOID':str})
assert not d.duplicated(['model','GEOID','target_month']).any()
assert d.groupby('model').size().eq(416).all()
assert d.groupby(['model','target_month']).GEOID.nunique().eq(32).all()
assert d.target_month.min()=='2025-05' and d.target_month.max()=='2026-07'
assert d.outcome_end_month.max()=='2026-09'
keys=[set(zip(g.GEOID,g.target_month)) for _,g in d.groupby('model')]
assert len(keys)==12 and all(k==keys[0] for k in keys)
raw=pd.read_csv(ROOT/'output/data_access_audit/new_haven_tract_month_counts.csv',dtype={'GEOID':str})
raw['period']=pd.PeriodIndex(raw.month,freq='M')
counts=raw.set_index(['GEOID','period']).filings_2020
sample=d[d.model.eq(selection['selected_learned'])]
for _,r in sample.iterrows():
    t=pd.Period(r.target_month,freq='M')
    observed=sum(counts.loc[(r.GEOID,t+j)] for j in range(3))
    assert np.isclose(r.three_month_cases,observed)
    assert np.isclose(r.three_month_rate,1000*observed/r.renter_households)
    assert np.isclose(r.expected_cases,r.prediction*r.renter_households/1000)
panel=pd.read_csv(OUT/'candidate_panel.csv',dtype={'GEOID':str})
assert panel.loc[panel.target_month.isin(['2026-08','2026-09']),'outcome_complete'].eq(False).all()
jan=panel[panel.target_month.eq('2023-01')]
assert pd.to_datetime(jan.label_date).eq(pd.Timestamp('2023-05-01')).all()
vm=pd.read_csv(OUT/'validation_metrics.csv')
for key,mask in [('selected_baseline',vm.model.isin(spec['baselines'])),('selected_learned',~vm.model.isin(spec['baselines']))]:
    assert selection[key]==vm[mask].sort_values(['MAE_total_rate','model']).iloc[0].model
metrics=pd.read_csv(OUT/'evaluation_metrics.csv').set_index('model')
for model,g in d.groupby('model'):
    assert np.isclose(np.abs(g.prediction-g.three_month_rate).mean(),metrics.loc[model,'MAE_total_rate'])
summary=json.loads((OUT/'summary.json').read_text())
periods=pd.PeriodIndex(summary['nonoverlap_origins'],freq='M')
assert len(periods)==5 and np.diff(periods.asi8).min()>=3
assert np.isfinite(d.prediction).all() and d.prediction.ge(0).all()
print('PASS: complete three-month sums, t+4 label dates, selection/fit availability, identical416keys, metrics, non-overlap spacing and incomplete-window exclusion')
