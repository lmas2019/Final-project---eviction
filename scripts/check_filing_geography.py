"""Compare aggregate filing products and tract vintages without reallocating cases."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT/'data/alignment'
OUT = ROOT/'output/model_panel'
OUT.mkdir(exist_ok=True,parents=True)
ids2020 = set(pd.read_csv(ROOT/'output/expanded_indicators/new_haven_acs2021_candidate_features.csv',dtype={'GEOID':str}).GEOID)
rel = pd.read_csv(SRC/'tract_2020_2010_relationship.txt',sep='|',dtype={'GEOID_TRACT_20':str,'GEOID_TRACT_10':str})
selected = rel[rel.GEOID_TRACT_20.isin(ids2020)]
old = selected.groupby('GEOID_TRACT_10').agg(city_land=('AREALAND_PART','sum'),old_land=('AREALAND_TRACT_10','first'))
old['city_land_fraction'] = old.city_land/old.old_land.where(old.old_land>0)
assert old.loc[old.old_land>0,'city_land_fraction'].gt(.99).all(), 'Partial old tract requires review'
ids2010 = set(old[old.city_land_fraction.gt(.99)].index)
old.to_csv(OUT/'ctdata_old_tract_land_membership.csv')
data = pd.read_csv(SRC/'ctdata_aggregate_snapshot.csv',dtype={'geo':str},usecols=['geo','geoType','FileDate','nFilings'])
data['month'] = pd.to_datetime(data.FileDate).dt.to_period('M').dt.to_timestamp()
assert not data.duplicated(['geoType','geo','FileDate']).any()
data = data[data.month.between('2020-01-01','2026-09-01')]
def aggregate(mask):
    return data[mask].groupby('month').nFilings.sum()
compare = pd.read_csv(ROOT/'output/data_access_audit/tract_town_reconciliation.csv',parse_dates=['month']).set_index('month')
compare['ctdata_2010_tract_sum'] = aggregate(data.geoType.eq('c')&data.geo.isin(ids2010))
compare['ctdata_union_2010_2020_sum'] = aggregate(data.geoType.eq('c')&data.geo.isin(ids2010|ids2020))
compare['ctdata_town_recomputed'] = aggregate(data.geoType.eq('t')&data.geo.eq('New Haven'))
assert np.allclose(compare.ctdata_town_recomputed,compare.ctdata_town_filings)
compare['town_minus_ctdata_2010'] = compare.ctdata_town_filings-compare.ctdata_2010_tract_sum
compare['ets2020_minus_ctdata2010'] = compare.ets_selected_tract_filings-compare.ctdata_2010_tract_sum
compare.to_csv(OUT/'filing_product_reconciliation.csv')
summary = {'months':len(compare),'ctdata_town_filings':int(compare.ctdata_town_filings.sum()),
    'ets_2020_tract_filings':int(compare.ets_selected_tract_filings.sum()),
    'ctdata_2010_tract_filings':int(compare.ctdata_2010_tract_sum.sum()),
    'ctdata_old_tracts_selected':len(ids2010),'ets_tracts_selected':len(ids2020),
    'status':'Not reconciled. Confirmed tract-vintage differences; deficits cannot be attributed or assigned from aggregate data alone.',
    'decision':'Retain ETS geocoded tract cases as target and flag coverage. No missing cases allocated; no individual records used.'}
(OUT/'reconciliation_summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
