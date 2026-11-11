"""Validate public-source joins and write feasibility outputs; does not train ML."""
from pathlib import Path
import io
import json
import zipfile
import pandas as pd
import shapefile
from shapely.geometry import shape

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/access_audit'
OUT = ROOT / 'output/data_access_audit'
OUT.mkdir(parents=True, exist_ok=True)

def boundary_reader(name):
    z = zipfile.ZipFile(RAW / name)
    stem = next(n[:-4] for n in z.namelist() if n.endswith('.shp'))
    return shapefile.Reader(**{s: io.BytesIO(z.read(stem + '.' + s)) for s in ['shp', 'shx', 'dbf']})

place = next(s for s in boundary_reader('ct_2020_place.zip').iterShapeRecords()
             if s.record.as_dict()['GEOID'] == '0952000')
city = shape(place.shape.__geo_interface__)
tracts, features = [], []
for record in boundary_reader('ct_2020_tract.zip').iterShapeRecords():
    props = record.record.as_dict()
    geom = shape(record.shape.__geo_interface__)
    fraction = geom.intersection(city).area / geom.area
    # Only nearly fully contained tracts are selected. Fraction is a geometric
    # check in native lon/lat, not a population weight or precise area estimate.
    if fraction > .99:
        tracts.append({'GEOID': props['GEOID'], 'city_overlap_fraction_approx': fraction})
        features.append({'type': 'Feature', 'properties': {'GEOID': props['GEOID'], 'name': props['NAMELSAD']},
                         'geometry': record.shape.__geo_interface__})
    elif fraction > .01:
        raise ValueError(f"Partial tract requires review: {props['GEOID']} ({fraction})")
areas = pd.DataFrame(tracts).sort_values('GEOID')
assert len(areas) > 0 and not areas.GEOID.duplicated().any()
# Preserve native NAD83 coordinates explicitly, rather than claim WGS84 conversion.
(OUT / 'new_haven_tracts_2020.geojson').write_text(json.dumps({
    'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'EPSG:4269'}},
    'features': features}))

for table in ['b25003', 'b25070', 'b19013', 'b23025']:
    frame = pd.read_csv(RAW / f'acs2021_{table}.dat', sep='|', dtype=str)
    frame = frame[frame.GEO_ID.str.startswith('1400000US09')].copy()
    frame['GEOID'] = frame.GEO_ID.str.removeprefix('1400000US')
    assert not frame.GEOID.duplicated().any()
    frame.to_csv(OUT / f'ct_acs2021_{table}.csv', index=False)
    areas = areas.merge(frame.drop(columns='GEO_ID'), on='GEOID', how='left', validate='one_to_one')

numeric = [c for c in areas if c.startswith('B')]
for c in numeric:
    areas[c] = pd.to_numeric(areas[c], errors='coerce')
    # ACS negative sentinels are not measured negative incomes/counts.
    areas[c] = areas[c].mask(areas[c] < 0)
areas['renter_households'] = areas.B25003_E003
areas['renter_households_moe'] = areas.B25003_M003
areas['rent_burden_computable_households'] = areas.B25070_E001 - areas.B25070_E011
areas['rent_burden_30plus_households'] = areas[['B25070_E007', 'B25070_E008', 'B25070_E009', 'B25070_E010']].sum(axis=1, min_count=4)
areas['rent_burden_30plus_share'] = areas.rent_burden_30plus_households / areas.rent_burden_computable_households.where(areas.rent_burden_computable_households > 0)
areas['median_household_income'] = areas.B19013_E001
areas['unemployment_share_acs'] = areas.B23025_E005 / areas.B23025_E003.where(areas.B23025_E003 > 0)
areas['renter_moe_fraction'] = areas.renter_households_moe / areas.renter_households.where(areas.renter_households > 0)
areas['acs_period'] = '2017-2021'
areas.to_csv(OUT / 'new_haven_tract_indicators_acs2021.csv', index=False)

filings = pd.read_csv(ROOT / 'data/raw/connecticut_monthly.csv', dtype={'GEOID': str})
filings['month'] = pd.to_datetime(filings.month, format='%m/%Y')
filings['filings_2020'] = pd.to_numeric(filings.filings_2020, errors='raise')
assert not filings.duplicated(['GEOID', 'month']).any()
selected = filings[filings.GEOID.isin(areas.GEOID)].copy()
missing_geos = sorted(set(areas.GEOID) - set(selected.GEOID))
assert not missing_geos, missing_geos
selected = selected[selected.month < '2026-10-01']
assert selected.filings_2020.notna().all() and selected.filings_2020.ge(0).all()
month_counts = selected.groupby('month').GEOID.nunique()
assert month_counts.eq(len(areas)).all(), 'Incomplete tract-month panel'
selected.to_csv(OUT / 'new_haven_tract_month_counts.csv', index=False)

# Compare two aggregate products; both share CT Fair Housing Center source
# lineage and therefore this is NOT an independent validation of completeness.
daily = pd.read_csv(ROOT / 'data/raw/new_haven_daily_ctdata.csv')
daily['month'] = pd.to_datetime(daily.FileDate).dt.to_period('M').dt.to_timestamp()
town = daily.groupby('month').nFilings.sum().rename('ctdata_town_filings')
spatial = selected.groupby('month').filings_2020.sum().rename('ets_selected_tract_filings')
comparison = pd.concat([town, spatial], axis=1).dropna()
comparison['difference_tract_minus_town'] = comparison.ets_selected_tract_filings - comparison.ctdata_town_filings
comparison.to_csv(OUT / 'tract_town_reconciliation.csv')

bls = json.loads((RAW / 'bls_city_unemployment_catalog_attempt.json').read_text())
bls_rows = bls['Results']['series'][0]['data']
monthly = pd.DataFrame([r for r in bls_rows if r['period'] != 'M13'])
monthly['value_numeric'] = pd.to_numeric(monthly.value, errors='coerce')
monthly.to_csv(OUT / 'bls_candidate_city_unemployment.csv', index=False)
bls_metadata = (RAW / 'bls_series_metadata.txt').read_text()
assert 'Unemployment Rate: New Haven city/town, CT (U)' in bls_metadata
assert 'LAUCT095200000000003' in bls_metadata
refreshed = pd.read_csv(RAW / 'ets_refreshed_monthly.csv', dtype={'GEOID': str})
refreshed['month'] = pd.to_datetime(refreshed.month, format='%m/%Y')
assert not refreshed.duplicated(['GEOID', 'month']).any()
new_city = refreshed[refreshed.GEOID.isin(areas.GEOID)]

summary = {
    'selected_city_tracts': len(areas),
    'city_geography': '2020 New Haven incorporated place 0952000; >99% tract containment check',
    'geometry_note': '2020 1:500,000 generalized boundaries, native NAD83; screening not cadastral precision',
    'filing_months': len(month_counts), 'filing_start': str(selected.month.min().date()),
    'filing_end': str(selected.month.max().date()), 'filing_tract_month_rows': len(selected),
    'missing_tract_ids': missing_geos,
    'zero_filing_cells': int(selected.filings_2020.eq(0).sum()),
    'tracts_missing_renter_estimate': int(areas.renter_households.isna().sum()),
    'tracts_zero_renters': int(areas.renter_households.eq(0).sum()),
    'tracts_renter_moe_over_30pct': int(areas.renter_moe_fraction.gt(.3).sum()),
    'tracts_missing_rent_burden_share': int(areas.rent_burden_30plus_share.isna().sum()),
    'tracts_missing_median_income': int(areas.median_household_income.isna().sum()),
    'tracts_missing_acs_unemployment': int(areas.unemployment_share_acs.isna().sum()),
    'renter_estimate_sum': float(areas.renter_households.sum()),
    'reconciliation_months': len(comparison),
    'reconciliation_exact_months': int(comparison.difference_tract_minus_town.eq(0).sum()),
    'reconciliation_absolute_difference_sum': float(comparison.difference_tract_minus_town.abs().sum()),
    'candidate_bls_series': bls['Results']['series'][0]['seriesID'],
    'candidate_bls_years': sorted(monthly.year.unique()),
    'candidate_bls_missing_observations': monthly.loc[monthly.value_numeric.isna(), ['year', 'period', 'value']].to_dict('records'),
    'bls_identity_status': 'Verified using official BLS la.area and la.series mirror metadata: New Haven city/town unemployment rate, unadjusted',
    'bls_metadata_note': 'Mirror metadata ends March-era history at 2026 M02; API observations extend to M09. Identity verified; latest metadata coverage differs.',
    'refreshed_ets_last_updated': refreshed.last_updated.dropna().unique().tolist(),
    'refreshed_ets_latest_month': str(new_city.month.max().date()),
    'refreshed_city_tract_ids': int(new_city.GEOID.nunique()),
}
(OUT / 'summary.json').write_text(json.dumps(summary, indent=2))
print(json.dumps(summary, indent=2))
