"""Check frozen-reference persistence, censoring and prediction preservation."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/missed_increase_followup'
e=pd.read_csv(OUT/'event_persistence.csv',dtype={'GEOID':str})
f=pd.read_csv(OUT/'future_warning_audit.csv',dtype={'GEOID':str})
assert len(e)==146 and not e.duplicated(['model','GEOID','event_month']).any()
assert len(f)==292
assert e.groupby('model').size().eq(73).all()
for _,r in e.iterrows():
    vals=[r.next_month_cases,r.second_next_month_cases]
    threshold=r.frozen_reference_cases+max(2,2*r.renter_households/1000)
    if any(pd.isna(v) for v in vals):
        assert r.followup_category=='incomplete_followup'
    else:
        first=vals[0]>=threshold-1e-9;second=vals[1]>=threshold-1e-9
        expected='both_following_months' if first and second else 'first_only' if first else 'second_only' if second else 'neither_following_month'
        assert r.followup_category==expected
assert e[e.model.eq('ols_history_structural')].missed_full_magnitude.sum()==72
assert not f.loc[~f.forecast_available,'forecast_expected_cases'].notna().any()
assert not f.loc[~f.forecast_available,'forecast_crosses_original_threshold'].notna().any()
assert not e.loc[e.is_observed_episode_onset].duplicated(['model','observed_threshold_episode']).any()
summary=json.loads((OUT/'followup_summary.json').read_text())
assert hashlib.sha256((ROOT/'output/panel_experiment_v2/evaluation_predictions.csv').read_bytes()).hexdigest()==summary['prediction_sha256']
assert ((pd.PeriodIndex(f.followup_month,freq='M')-pd.PeriodIndex(f.event_month,freq='M')).map(lambda v:v.n).to_numpy()==f.followup_offset_months).all()
print('PASS: frozen-reference follow-up classifications, censoring, episode onsets, absent forecasts not treated as warnings, calendar offsets, unchanged prediction hash')
