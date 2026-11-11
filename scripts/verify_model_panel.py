"""Independent output checks for key alignment failures; no model fitting."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/model_panel'
p=pd.read_csv(OUT/'candidate_tract_month_panel.csv',dtype={'GEOID':str})
timing=pd.read_csv(OUT/'monthly_input_timing.csv')
manifest=json.loads((OUT/'panel_manifest.json').read_text())
origin=pd.to_datetime(timing.forecast_origin)
for c in timing:
    if c.endswith('_available_at'):
        assert (pd.to_datetime(timing[c])<=origin).all(),c
assert p.groupby('target_month').GEOID.nunique().eq(32).all()
assert not p.duplicated(['GEOID','target_month']).any()
for c in ['city_unemployment_pct','city_unemployment_change_3m_pp','city_zori_growth_12m','state_initial_claims_4wk_mean']:
    assert p.groupby('target_month')[c].nunique(dropna=False).eq(1).all(),c
for name,cols in manifest['features'].items():
    assert not (set(cols)&set(manifest['prohibited_predictors'])),name
    assert p[f'eligible_{name}'].equals(p[cols].notna().all(axis=1)),name
assert not any(c.startswith('diagnostic_') for c in p)

# Fixed sample verification against source keys rather than positional shifts:
# Jan 2023 forecasts must use Nov 2022 filing counts, not Dec/Jan counts.
raw=pd.read_csv(ROOT/'output/data_access_audit/new_haven_tract_month_counts.csv',dtype={'GEOID':str})
raw['month']=pd.to_datetime(raw.month)
sample=p[p.target_month.eq('2023-01')].set_index('GEOID')
nov=raw[raw.month.eq('2022-11-01')].set_index('GEOID').filings_2020.reindex(sample.index)
assert np.allclose(sample.filing_history_1,1000*nov/sample.renter_households)
# Missing October 2025 unemployment must not be forward-filled. It affects
# Jan 2026 level and Apr 2026 three-month change under the declared lag.
assert p.loc[p.target_month.eq('2026-01'),'city_unemployment_pct'].isna().all()
assert p.loc[p.target_month.eq('2026-04'),'city_unemployment_change_3m_pp'].isna().all()
assert p.loc[p.target_month.isin(['2026-01','2026-04']),'eligible_common_comparison'].eq(False).all()
print('PASS: unique panel, source timing, shared geography, predictor exclusions, sample lag arithmetic, and missing-value propagation')
