"""Check atlas values against saved predictions; no fitting or rendering."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/map_atlas_v2'
manifest=json.loads((OUT/'atlas_manifest.json').read_text())
m=pd.read_csv(OUT/'mapped_tract_month_values.csv',dtype={'GEOID':str})
p=pd.read_csv(ROOT/'output'/manifest['experiment_directory']/'evaluation_predictions.csv',dtype={'GEOID':str})
assert len(m)==544 and not m.duplicated(['GEOID','target_month']).any()
assert m.groupby('target_month').GEOID.nunique().eq(32).all()
assert not m.target_month.isin(manifest['excluded_evaluation_months']).any()
for name,col in zip(manifest['models'],['baseline_rate','regression_rate']):
    joined=m.merge(p[p.model.eq(name)],on=['GEOID','target_month'],suffixes=('_map','_source'),validate='one_to_one')
    assert np.allclose(joined[col],joined.prediction)
    assert np.allclose(joined.target_filings_map,joined.target_filings_source)
assert np.allclose(m.baseline_expected_cases,m.baseline_rate*m.renter_households/1000)
assert np.allclose(m.regression_expected_cases,m.regression_rate*m.renter_households/1000)
assert m.groupby('target_month').flag_high_denominator_uncertainty.sum().eq(3).all()
for month in m.target_month.unique():
    assert (OUT/f'{month}_rates.png').stat().st_size>10000
    assert (m.loc[m.target_month.eq(month),['target_rate_per1000_2021_renters','baseline_rate','regression_rate']]<manifest['rate_bins'][-1]).all().all()
assert (OUT/manifest['count_map']).stat().st_size>10000
print('PASS: 544 mapped keys, exact v2 predictions/outcomes, rate-count conversion, 3 uncertainty flags each month, common bins, and all 18 map images')
