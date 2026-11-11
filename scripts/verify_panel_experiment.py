"""Verify saved rolling-fit and evaluation invariants without refitting."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/panel_experiment_v2'
spec=json.loads((ROOT/'model_experiment_spec_v2.json').read_text())
audit=pd.read_csv(OUT/'training_availability_audit.csv',parse_dates=['forecast_origin','latest_training_label_available'])
assert (audit.latest_training_label_available<=audit.forecast_origin).all()
assert (pd.to_datetime(audit.latest_training_target+'-01')<audit.forecast_origin).all()
d=pd.read_csv(OUT/'evaluation_predictions.csv',dtype={'GEOID':str})
assert not d.duplicated(['scenario','model','GEOID','target_month']).any()
assert (d.prediction>=0).all() and np.isfinite(d.prediction).all()
keys=[set(zip(g.GEOID,g.target_month)) for _,g in d.groupby('model')]
assert len(keys)==12 and all(k==keys[0] for k in keys)
assert len(keys[0])==544
metrics=pd.read_csv(OUT/'evaluation_metrics.csv').set_index('model')
for name,g in d.groupby('model'):
    assert np.isclose(np.abs(g.prediction-g.target_rate_per1000_2021_renters).mean(),metrics.loc[name,'MAE_rate'])
v=pd.read_csv(OUT/'validation_grid_metrics.csv')
selection=json.loads((OUT/'validation_selection.json').read_text())
assert pd.Timestamp(selection['validation_labels_available_at'])<=pd.Timestamp(spec['evaluation_start']+'-01')
baseline=set(['latest_available','trailing_mean_3','trailing_mean_6','seasonal_naive'])
for key,mask in [('selected_baseline',v.model.isin(baseline)),('selected_learned',~v.model.isin(baseline))]:
    assert selection[key]==v[mask].sort_values(['MAE_rate','model']).iloc[0].model
sens=pd.read_csv(OUT/'sensitivity_predictions.csv',dtype={'GEOID':str})
assert not sens[sens.scenario.eq('exclude_uncertain_denominators')].flag_high_denominator_uncertainty.any()
assert d.target_month.min()==spec['evaluation_start'] and d.target_month.max()==spec['evaluation_end']
assert not d.target_month.isin(['2026-01','2026-04']).any()
print('PASS: all fit-label and selection-availability dates, identical 544 evaluation keys for 12 methods, recomputed errors, validation-only selection, clipping, and uncertainty exclusion')
