"""Prepare candidate indicators and coverage checks, without fitting a model.

Values are observation-period data, NOT an as-of joined training panel. Consult
release dates/lag requirements before making predictors from any column.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/expanded_sources'
OUT = ROOT / 'output/expanded_indicators'
OUT.mkdir(parents=True, exist_ok=True)
base = pd.read_csv(ROOT / 'output/data_access_audit/new_haven_tract_indicators_acs2021.csv', dtype={'GEOID': str})
geoids = set(base.GEOID)
summary = {'acs_tables': [], 'claims': [], 'zillow': [], 'bls': []}
for path in sorted(RAW.glob('acs2021_*.dat')):
    parts = []
    for chunk in pd.read_csv(path, sep='|', dtype=str, chunksize=20000):
        ct = chunk[chunk.GEO_ID.str.startswith('1400000US09')].copy()
        if not ct.empty:
            ct['GEOID'] = ct.GEO_ID.str.removeprefix('1400000US')
            parts.append(ct)
    ct = pd.concat(parts, ignore_index=True)
    assert not ct.GEOID.duplicated().any()
    selected = ct[ct.GEOID.isin(geoids)].copy()
    assert set(selected.GEOID) == geoids, f'Missing New Haven tract in {path.name}'
    for c in selected.columns:
        if c.startswith('B'):
            selected[c] = pd.to_numeric(selected[c], errors='coerce')
            selected[c] = selected[c].mask(selected[c] < 0)
    selected.to_csv(OUT / (path.stem + '_new_haven.csv'), index=False)
    base = base.merge(selected.drop(columns='GEO_ID'), on='GEOID', how='left', validate='one_to_one')
    summary['acs_tables'].append({'table': path.stem, 'tracts': len(selected),
                                  'estimate_columns': sum(c.startswith('B') and '_E' in c for c in selected)})

definitions = {}
features = pd.DataFrame({'GEOID': base.GEOID})
def estimate(name, col, interpretation):
    features[name] = base[col]
    definitions[name] = {'formula': col, 'interpretation': interpretation}
def ratio(name, nums, denom, interpretation):
    if isinstance(nums, str): nums = [nums]
    features[name] = base[nums].sum(axis=1, min_count=len(nums)) / base[denom].where(base[denom] > 0)
    definitions[name] = {'numerator': nums, 'denominator': denom, 'interpretation': interpretation}

estimate('renter_households', 'B25003_E003', 'Renter occupied households; denominator/exposure')
ratio('renter_share', 'B25003_E003', 'B25003_E001', 'Renter occupied share of occupied units')
estimate('median_gross_rent_2021_dollars', 'B25064_E001', 'Cash-rent households; median gross rent')
estimate('median_household_income_2021_dollars', 'B19013_E001', 'All households; not renter-only income')
ratio('household_poverty_share', 'B17017_E002', 'B17017_E001', 'All household poverty share; not renter-only')
ratio('snap_household_share', 'B22010_E002', 'B22010_E001', 'Households reporting SNAP receipt')
ratio('cash_assistance_household_share', 'B19057_E002', 'B19057_E001', 'Households reporting public assistance income')
ratio('acs_unemployment_share', 'B23025_E005', 'B23025_E003', 'Unemployed share of civilian labor force; slow period estimate')
features['rent_burden_30plus_share'] = base.rent_burden_30plus_share
definitions['rent_burden_30plus_share'] = {'formula': '(B25070_E007+E008+E009+E010)/(B25070_E001-E011)', 'interpretation': 'Renters with computable burden; excludes not-computed category'}
features['severe_rent_burden_share'] = base.B25070_E010 / (base.B25070_E001-base.B25070_E011).where((base.B25070_E001-base.B25070_E011) > 0)
definitions['severe_rent_burden_share'] = {'formula': 'B25070_E010/(B25070_E001-B25070_E011)', 'interpretation': 'Rent at least 50% of income among computable renter burden'}
ratio('renters_in_2to4unit_buildings_share', ['B25032_E016', 'B25032_E017'], 'B25032_E013', 'Renter households in 2-4 unit buildings')
ratio('renters_in_5plusunit_buildings_share', [f'B25032_E{i:03}' for i in range(18,22)], 'B25032_E013', 'Renter households in 5+ unit buildings')
ratio('renter_overcrowding_share', ['B25014_E011','B25014_E012','B25014_E013'], 'B25014_E008', 'Renter households above one occupant per room')
ratio('renter_severe_overcrowding_share', ['B25014_E012','B25014_E013'], 'B25014_E008', 'Renter households above 1.5 occupants per room')
ratio('for_rent_share_of_vacant_units', 'B25004_E002', 'B25004_E001', 'Composition of vacant units; NOT rental vacancy rate')
ratio('pre1940_housing_share', 'B25034_E011', 'B25034_E001', 'All housing units built before 1940')
ratio('renter_no_vehicle_share', 'B25044_E010', 'B25044_E009', 'Renter households with no vehicle available; shell-checked')
ratio('households_with_children_share', 'B11005_E002', 'B11005_E001', 'All households with under-18 members; not renter-only')
ratio('renter_population_moved_last_year_share', ['B07013_E009','B07013_E012','B07013_E015','B07013_E018'], 'B07013_E003', 'Persons age 1+ in renter-occupied households, not household turnover rate')
features['renter_estimate_moe_fraction'] = base.renter_moe_fraction
definitions['renter_estimate_moe_fraction'] = {'formula': 'B25003_M003/B25003_E003', 'interpretation': 'Data-quality flag; not a housing-distress predictor'}
assert np.isfinite(features.select_dtypes('number').to_numpy()[~features.select_dtypes('number').isna().to_numpy()]).all()
for name in features:
    if name.endswith('_share'):
        assert features[name].dropna().between(0,1).all(), name
base.to_csv(OUT / 'new_haven_acs2021_all_estimates_and_moes.csv', index=False)
features.to_csv(OUT / 'new_haven_acs2021_candidate_features.csv', index=False)
(OUT / 'feature_definitions.json').write_text(json.dumps({
    'period': '2017-2021', 'first_public_release': '2022-12-08',
    'note': 'No monthly change implied; derived MOEs not yet calculated. Feature values not automatically approved for modeling.',
    'definitions': definitions}, indent=2))
summary['acs_named_measurements'] = len(definitions)
summary['acs_named_missing_by_column'] = features.isna().sum().to_dict()

for kind, datecol in [('initial_claims','New Claim Date'), ('continued_claims','Date')]:
    data = pd.read_csv(RAW / f'{kind}_all_towns.csv')
    data = data[data.Town.astype(str).str.casefold().eq('new haven')].copy()
    data['week_date'] = pd.to_datetime(data[datecol], format='%m/%d/%Y')
    data['claims'] = pd.to_numeric(data['Number of Claims'], errors='coerce')
    assert not data.week_date.duplicated().any()
    data = data.sort_values('week_date')
    data.to_csv(OUT / f'new_haven_{kind}_weekly.csv', index=False)
    data['month'] = data.week_date.dt.to_period('M')
    monthly = data.groupby('month').agg(weekly_observations=('claims','size'), nonmissing_weeks=('claims','count'), mean_weekly_claims=('claims','mean'), sum_weekly_claims=('claims',lambda s:s.sum(min_count=1)))
    monthly.to_csv(OUT / f'new_haven_{kind}_monthly_observed_weeks.csv')
    summary['claims'].append({'kind':kind,'weekly_rows':len(data),'start':str(data.week_date.min().date()),'end':str(data.week_date.max().date()),'missing_values':int(data.claims.isna().sum())})

for geo in ['city','zip','metro']:
    data = pd.read_csv(RAW / f'zillow_{geo}_zori.csv', dtype={'RegionName':str})
    if geo == 'zip':
        selected = data[data.State.eq('CT') & data.City.eq('New Haven')].copy()
    else:
        selected = data[data.RegionName.str.contains('New Haven',case=False,na=False) & data.StateName.eq('CT')].copy()
    assert not selected.empty and not selected.RegionID.duplicated().any()
    datecols = [c for c in selected if len(c)==10 and c[4]=='-' and c[7]=='-']
    selected.to_csv(OUT / f'new_haven_zillow_{geo}_wide.csv', index=False)
    long = selected.melt(id_vars=['RegionID','RegionName'],value_vars=datecols,var_name='observation_date',value_name='zori')
    long['month'] = pd.to_datetime(long.observation_date).dt.to_period('M')
    long = long.sort_values(['RegionID','month'])
    assert not long.duplicated(['RegionID','month']).any()
    for lag in [3,12]:
        long[f'growth_{lag}months'] = long.zori / long.groupby('RegionID').zori.shift(lag) - 1
    long.to_csv(OUT / f'new_haven_zillow_{geo}_monthly.csv',index=False)
    summary['zillow'].append({'geography':geo,'regions':selected.RegionName.tolist(),
        'coverage':[{'region':str(n),'first_nonmissing':str(g.loc[g.zori.notna(),'month'].min()),'last_nonmissing':str(g.loc[g.zori.notna(),'month'].max()),'nonmissing_months':int(g.zori.notna().sum())} for n,g in long.groupby('RegionName')]})

for kind in ['unemployed','employed','labor_force']:
    obj = json.loads((RAW / f'bls_city_{kind}.json').read_text())
    s = obj['Results']['series'][0]
    data = pd.DataFrame(s['data'])
    data = data[data.period.ne('M13')].copy()
    data['month'] = pd.to_datetime(data.year+'-'+data.period.str[1:]+'-01').dt.to_period('M')
    data['value_numeric'] = pd.to_numeric(data.value, errors='coerce')
    assert not data.month.duplicated().any()
    data.sort_values('month').to_csv(OUT / f'new_haven_bls_{kind}_monthly.csv',index=False)
    summary['bls'].append({'kind':kind,'series':s['seriesID'],'months':len(data),'first':str(data.month.min()),'last':str(data.month.max()),'missing':int(data.value_numeric.isna().sum())})

(OUT / 'coverage_summary.json').write_text(json.dumps(summary,indent=2))
summary['state_claims'] = []
for kind, series in [('initial','CTICLAIMS'), ('continued','CTCCLAIMS')]:
    p = RAW / f'fred_ct_{kind}_claims_weekly.csv'
    if not p.exists():
        continue
    data = pd.read_csv(p)
    assert series in data.columns and len(data.columns) == 2
    data['week_date'] = pd.to_datetime(data.iloc[:,0])
    data['claims'] = pd.to_numeric(data[series], errors='coerce')
    assert not data.week_date.duplicated().any()
    data.sort_values('week_date').to_csv(OUT / f'connecticut_{kind}_claims_weekly.csv',index=False)
    summary['state_claims'].append({'kind':kind,'series':series,'rows':len(data),
        'first':str(data.week_date.min().date()),'last':str(data.week_date.max().date()),
        'missing':int(data.claims.isna().sum()),'scope':'Statewide, not New Haven'})
summary['all_acs_estimate_columns'] = sum('_E' in c and c.startswith('B') for c in base)
(OUT / 'coverage_summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
