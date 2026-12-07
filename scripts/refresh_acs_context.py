"""Refresh official ACS context and verify changed Connecticut tract identifiers."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
import hashlib
import io
import json
import zipfile
import pandas as pd
import shapefile
from shapely.geometry import shape

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/acs_refresh'
OUT = ROOT / 'output/acs_refresh'
RAW.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)


def acquire(name, url):
    path = RAW / name
    metadata = path.with_suffix(path.suffix + '.source.json')
    if path.exists() and metadata.exists():
        return path
    temporary = path.with_suffix(path.suffix + '.partial')
    digest = hashlib.sha256()
    with urlopen(url, timeout=120) as response, temporary.open('wb') as target:
        while block := response.read(1024 * 1024):
            digest.update(block)
            target.write(block)
    with temporary.open('rb') as source:
        prefix = source.read(100)
    if prefix.lstrip().startswith(b'<'):
        raise ValueError(f'Unexpected HTML for {name}')
    temporary.replace(path)
    metadata.write_text(json.dumps({'url': url, 'retrieved_utc': datetime.now(timezone.utc).isoformat(),
        'sha256': digest.hexdigest(), 'bytes': path.stat().st_size}, indent=2))
    return path


def tract_crosswalk():
    path = acquire('cb_2024_09_tract_500k.zip', 'https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_09_tract_500k.zip')
    with zipfile.ZipFile(path) as archive:
        stem = next(name[:-4] for name in archive.namelist() if name.endswith('.shp'))
        reader = shapefile.Reader(**{ext: io.BytesIO(archive.read(stem + '.' + ext)) for ext in ['shp', 'shx', 'dbf']})
        current = [(record.record.as_dict(), shape(record.shape.__geo_interface__)) for record in reader.iterShapeRecords()]
    original = json.loads((ROOT / 'output/data_access_audit/new_haven_tracts_2020.geojson').read_text())['features']
    rows = []
    for feature in original:
        old_id = feature['properties']['GEOID']
        old_shape = shape(feature['geometry'])
        candidates = [(properties, geom) for properties, geom in current if properties['GEOID'][-6:] == old_id[-6:] and geom.intersects(old_shape)]
        if not candidates:
            raise ValueError(f'No new tract candidate for {old_id}')
        best = max(candidates, key=lambda item: item[1].intersection(old_shape).area)
        properties, new_shape = best
        overlap = new_shape.intersection(old_shape).area
        rows.append({'GEOID': old_id, 'GEOID_2024': properties['GEOID'],
            'old_overlap_fraction_approx': overlap / old_shape.area,
            'new_overlap_fraction_approx': overlap / new_shape.area})
    result = pd.DataFrame(rows)
    result.to_csv(OUT / 'tract_2020_to_2024_geometry_check.csv', index=False)
    assert len(result) == 32 and not result.GEOID_2024.duplicated().any()
    relation_path = acquire('acs22_cousub22_tract22_st09.txt', 'https://www2.census.gov/geo/docs/maps-data/data/rel2022/acs22_cousub22_tract22_st09.txt')
    relation = pd.read_csv(relation_path, sep='|', dtype=str, encoding='utf-8-sig')
    official_city = relation[relation.NAMELSAD_COUSUB_22.eq('New Haven town')]
    assert set(result.GEOID_2024) == set(official_city.GEOID_TRACT_22), 'City membership differs from official relationship'
    assert result.GEOID.str[-6:].equals(result.GEOID_2024.str[-6:])
    # Cartographic simplification differs across vintages. The Census states the
    # county-equivalent transition preserves tract boundaries. Confirm membership
    # and tract codes with the official relationship, retaining geometric flags.
    result['cartographic_overlap_below_98pct'] = result[['old_overlap_fraction_approx', 'new_overlap_fraction_approx']].min(axis=1) < .98
    result['official_city_membership_verified'] = True
    result.to_csv(OUT / 'tract_2020_to_2024_geometry_check.csv', index=False)
    return result


def table_extract(table, year, product, targets):
    term = '5y' if product == '5YRData' else '1y'
    prefix = f'acsdt{term}{year}'
    url = f'https://www2.census.gov/programs-surveys/acs/summary_file/{year}/table-based-SF/data/{product}/{prefix}-{table}.dat'
    reuse = ROOT / 'data/zip_denominators' / f'acs2024_{table}.dat'
    path = reuse if year == 2024 and reuse.exists() else acquire(f'acs{year}_{term}_{table}.dat', url)
    pieces = []
    for chunk in pd.read_csv(path, sep='|', dtype=str, chunksize=20000):
        selected = chunk[chunk.GEO_ID.isin(targets)].copy()
        if len(selected):
            pieces.append(selected)
    if not pieces:
        raise ValueError(f'No matching geography in {year} {table}')
    result = pd.concat(pieces, ignore_index=True)
    assert set(result.GEO_ID) == set(targets)
    for column in result.columns:
        if column.startswith('B'):
            result[column] = pd.to_numeric(result[column], errors='coerce').mask(lambda x: x < 0)
    result.to_csv(OUT / f'acs{year}_{term}_{table}_selected.csv', index=False)
    print(f'Acquired {year} {term} {table}, {len(result)} geographies', flush=True)
    return result


def main():
    crosswalk = tract_crosswalk()
    targets = ['1400000US' + geoid for geoid in crosswalk.GEOID_2024]
    tables = ['b25003', 'b25070', 'b25013', 'b25106', 'b17015']
    with ThreadPoolExecutor(max_workers=3) as pool:
        frames = list(pool.map(lambda table: table_extract(table, 2024, '5YRData', targets), tables))
    combined = frames[0]
    for frame in frames[1:]:
        combined = combined.merge(frame, on='GEO_ID', validate='one_to_one')
    combined['GEOID_2024'] = combined.GEO_ID.str[-11:]
    combined = crosswalk.merge(combined, on='GEOID_2024', validate='one_to_one')
    features = combined[['GEOID', 'GEOID_2024']].copy()
    features['renter_households'] = combined.B25003_E003
    features['rent_burden_30plus_count'] = combined[[f'B25070_E{i:03}' for i in range(7, 11)]].sum(axis=1, min_count=4)
    features['renter_zero_negative_household_income_count'] = combined.B25106_E045
    features['poor_families_ssi_cash_assistance_count'] = combined[['B17015_E' + i for i in ['005', '008', '013', '016', '020', '023']]].sum(axis=1, min_count=6)
    for name, cell in [('below_high_school', '008'), ('high_school', '009'), ('some_college_associate', '010'), ('bachelor_plus', '011')]:
        features['renter_householder_education_' + name + '_count'] = combined['B25013_E' + cell]
    assert features.iloc[:, 2:].notna().all().all()
    assert (features.filter(like='renter_householder_education_').sum(axis=1) == features.renter_households).all()
    features['acs_period'] = '2020-2024'
    features['release_date'] = '2026-01-29'
    features.to_csv(OUT / 'martian_eight_acs_counts_2024_on_pilot_geoids.csv', index=False)
    combined.to_csv(OUT / 'acs2024_source_cells_and_moes_32tracts.csv', index=False)
    city = '1600000US0952000'
    with ThreadPoolExecutor(max_workers=2) as pool:
        city_tables = list(pool.map(lambda table: table_extract(table, 2025, '1YRData', [city]), ['b25003', 'b17001']))
    summary = {'tracts': len(features), 'five_year_period': '2020-2024', 'release_date': '2026-01-29',
        'minimum_geometry_overlap_approx': float(crosswalk[['old_overlap_fraction_approx','new_overlap_fraction_approx']].min().min()),
        'changed_GEOIDs': int(crosswalk.GEOID.ne(crosswalk.GEOID_2024).sum()),
        'acs2025_one_year_city_tables': ['B25003', 'B17001'], 'city_release_date': '2026-10-29',
        'city2025_available_for_april_september_forecasts': False,
        'note': '2025 five-year download probe returned HTTP401; current release schedule lists remaining products forthcoming. Five-year acquisition uses 2024.'}
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == '__main__':
    main()
