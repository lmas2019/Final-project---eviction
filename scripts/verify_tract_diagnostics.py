"""Independent event/error checks, without modifying forecasts or fitting."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/tract_diagnostics'
s=json.loads((OUT/'diagnostic_summary.json').read_text())
d=pd.read_csv(OUT/'tract_month_diagnostic_values.csv',dtype={'GEOID':str})
assert not d.duplicated(['model','GEOID','target_month']).any()
assert len(d)==1088
assert d.groupby(['model','target_month']).GEOID.nunique().eq(32).all()
assert np.allclose(d.error_rate,d.prediction-d.target_rate_per1000_2021_renters)
assert np.allclose(d.observed_change_count,d.target_filings-d.filing_history_mean_3*d.renter_households/1000)
actual=(d.observed_change_rate>=2-1e-9)&(d.observed_change_count>=2-1e-9)
alert=(d.predicted_change_rate>=2-1e-9)&(d.predicted_change_count>=2-1e-9)
assert np.array_equal(actual,d.observed_material_increase)
assert np.array_equal(alert,d.predicted_material_increase)
assert np.array_equal(actual&~alert,d.missed_material_increase)
events=pd.read_csv(OUT/'increase_detection_all_methods.csv')
for model,g in d.groupby('model'):
    m=events[(events.model==model)&events.definition.str.startswith('illustrative material')].iloc[0]
    assert m.events==g.observed_material_increase.sum()==73
    assert m.missed_events==g.missed_material_increase.sum()
    assert m.true_positive+m.false_alerts==m.alerts
    assert m.true_positive+m.missed_events+m.false_alerts+m.true_negative==544
    # Same observed event labels for both methods.
keys=d.pivot(index=['GEOID','target_month'],columns='model',values='observed_material_increase')
assert keys.iloc[:,0].equals(keys.iloc[:,1])
thresholds=pd.read_csv(OUT/'threshold_sensitivity.csv')
for model,g in thresholds.groupby('model'):
    assert len(g)==9
    for case,subset in g.groupby('minimum_case_increase'):
        assert subset.sort_values('minimum_rate_increase').events.diff().dropna().le(0).all()
assert hashlib.sha256((ROOT/'output/panel_experiment_v2/evaluation_predictions.csv').read_bytes()).hexdigest()==s['source_prediction_sha256']
print('PASS: 1088 selected-method rows, 73 identical event labels, threshold arithmetic, confusion matrices, monotonic event thresholds and unchanged source predictions')
