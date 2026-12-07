"""Acquire public ACS and BLS inputs for the New Haven MARTIAN adaptation."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
import hashlib
import json
import shutil
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/martian_inputs'
OUT = ROOT / 'output/martian_inputs'
RAW.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
BASE = 'https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/data/5YRData/'
SECTORS = {
    'mining_logging_construction': '15000000',
    'manufacturing': '30000000',
    'trade_transportation_utilities': '40000000',
    'information': '50000000',
    'financial_activities': '55000000',
    'professional_business_services': '60000000',
    'education_health_services': '65000000',
    'leisure_hospitality': '70000000',
    'other_services': '80000000',
    'government': '90000000',
}


def download(name, url, expected):
    path = RAW / name
    metadata = path.with_suffix(path.suffix + '.source.json')
    if path.exists() and metadata.exists():
        return path
    partial = path.with_suffix(path.suffix + '.partial')
    digest = hashlib.sha256()
    with urlopen(url, timeout=120) as response, partial.open('wb') as target:
        while block := response.read(1024 * 1024):
            digest.update(block)
            target.write(block)
    if expected == 'pipe':
        with partial.open('rb') as source:
            assert b'GEO_ID|' in source.readline(), 'Unexpected ACS header'
    if expected == 'bls':
        data = json.loads(partial.read_bytes())
        assert data.get('status') == 'REQUEST_SUCCEEDED', data.get('message')
        assert data['Results']['series'][0].get('data'), 'No BLS observations'
    partial.replace(path)
    metadata.write_text(json.dumps({
        'url': url, 'retrieved_utc': datetime.now(timezone.utc).isoformat(),
        'bytes': path.stat().st_size, 'sha256': digest.hexdigest(),
    }, indent=2), encoding='utf-8')
    return path


def get_acs(table):
    path = download(f'acs2021_{table}.dat', BASE + f'acsdt5y2021-{table}.dat', 'pipe')
    wanted = set(pd.read_csv(ROOT / 'output/data_access_audit/new_haven_tract_indicators_acs2021.csv', dtype=str).GEOID)
    parts = []
    for chunk in pd.read_csv(path, sep='|', dtype=str, chunksize=20000):
        chunk['GEOID'] = chunk.GEO_ID.str.removeprefix('1400000US')
        selected = chunk[chunk.GEOID.isin(wanted)].copy()
        if len(selected):
            parts.append(selected)
    result = pd.concat(parts, ignore_index=True)
    assert set(result.GEOID) == wanted and not result.GEOID.duplicated().any()
    for column in result.columns:
        if column.startswith('B'):
            result[column] = pd.to_numeric(result[column], errors='coerce').mask(lambda x: x < 0)
    result.to_csv(OUT / f'acs2021_{table}_32tracts.csv', index=False)
    print(f'Acquired {table}: {len(result)} pilot tracts', flush=True)
    return result.drop(columns='GEO_ID')


def get_bls(item):
    label, series = item
    url = f'https://api.bls.gov/publicAPI/v2/timeseries/data/{series}?startyear=2017&endyear=2026'
    try:
        path = download(f'{series}.json', url, 'bls')
        response = json.loads(path.read_bytes())
        actual = response['Results']['series'][0]
        assert actual['seriesID'] == series
        rows = []
        for observation in actual['data']:
            period = observation['period']
            if period.startswith('M') and 1 <= int(period[1:]) <= 12:
                rows.append({
                    'series_id': series, 'feature': label,
                    'month': observation['year'] + '-' + period[1:],
                    'value': None if observation['value'] == '-' else float(observation['value']),
                    'source_value': observation['value'],
                    'footnotes': json.dumps(observation.get('footnotes', [])),
                    'units': 'percent' if label == 'metro_unemployment_rate' else 'thousands of employees',
                    'seasonal_adjustment': 'not seasonally adjusted',
                })
        print(f'Acquired {label}: {len(rows)} monthly observations', flush=True)
        return {'feature': label, 'series_id': series, 'status': 'acquired', 'rows': rows,
                'api_messages': response.get('message', [])}
    except Exception as error:
        print(f'Failed {label}: {error}', flush=True)
        return {'feature': label, 'series_id': series, 'status': 'failed', 'error': str(error)}


def main():
    source = Path(r'C:\Users\lisas\Downloads\211_six_month_data_entry.xlsx')
    if source.exists():
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        archive = ROOT / 'data/211_manual'
        archive.mkdir(parents=True, exist_ok=True)
        saved = archive / f'211_user_entry_{digest[:12]}.xlsx'
        if not saved.exists():
            shutil.copyfile(source, saved)
        (archive / f'{digest[:12]}.source.json').write_text(json.dumps({
            'source': str(source), 'sha256': digest, 'received_utc': datetime.now(timezone.utc).isoformat(),
            'status': 'user-entered observations, pending full audit',
            'note': 'User reported unavailable ZIPs and site issues; suppression reason unconfirmed.',
        }, indent=2), encoding='utf-8')

    if '--labor-only' in sys.argv:
        features = pd.read_csv(OUT / 'martian_eight_acs_counts_32tracts.csv', dtype={'GEOID': str})
    else:
        with ThreadPoolExecutor(max_workers=3) as pool:
            tables = list(pool.map(get_acs, ['b25013', 'b25106', 'b17015']))
        base = pd.read_csv(ROOT / 'output/data_access_audit/new_haven_tract_indicators_acs2021.csv', dtype={'GEOID': str})
        for table in tables:
            base = base.merge(table, on='GEOID', validate='one_to_one')
        features = base[['GEOID']].copy()
        features['renter_households'] = base.B25003_E003
        features['rent_burden_30plus_count'] = base[[f'B25070_E{i:03}' for i in range(7, 11)]].sum(axis=1, min_count=4)
        features['renter_zero_negative_household_income_count'] = base.B25106_E045
        benefit = ['005', '008', '013', '016', '020', '023']
        features['poor_families_ssi_cash_assistance_count'] = base[['B17015_E' + cell for cell in benefit]].sum(axis=1, min_count=6)
        for name, cell in [('below_high_school', '008'), ('high_school', '009'), ('some_college_associate', '010'), ('bachelor_plus', '011')]:
            features['renter_householder_education_' + name + '_count'] = base['B25013_E' + cell]
        assert len(features) == 32 and not features.GEOID.duplicated().any()
        education = features.filter(like='renter_householder_education_')
        assert (education.sum(axis=1, min_count=4) == features.renter_households).all()
        assert features.iloc[:, 1:].notna().all().all() and (features.iloc[:, 1:] >= 0).all().all()
        features['acs_period'] = '2017-2021'
        features.to_csv(OUT / 'martian_eight_acs_counts_32tracts.csv', index=False)
        base.to_csv(OUT / 'acs_source_cells_with_moes_32tracts.csv', index=False)

    series = [(name, 'SMU0935300' + code + '01') for name, code in SECTORS.items()]
    series.append(('metro_unemployment_rate', 'LAUMT093530000000003'))
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(get_bls, series))
    rows = [row for result in results for row in result.get('rows', [])]
    if rows:
        long = pd.DataFrame(rows).sort_values(['feature', 'month'])
        assert not long.duplicated(['feature', 'month']).any()
        long.to_csv(OUT / 'bls_metro_labor_monthly_long.csv', index=False)
        wide = long.pivot(index='month', columns='feature', values='value')
        wide.to_csv(OUT / 'bls_metro_labor_monthly_wide.csv')
        coverage = long.groupby(['feature', 'series_id']).agg(first_month=('month', 'min'), last_month=('month', 'max'), observations=('value', 'count')).reset_index()
        coverage.to_csv(OUT / 'bls_coverage.csv', index=False)
    summary = {
        'acs_tracts': len(features), 'acs_candidate_features': 8,
        'acs_missing_cells': int(features.iloc[:, 1:9].isna().sum().sum()),
        'bls_results': [{key: value for key, value in result.items() if key != 'rows'} for result in results],
        'bls_observations': len(rows),
        'geography': 'New Haven metropolitan area, series identifiers from official BLS publications. Metro definition continuity needs review.',
        'model_ready': False,
        'remaining_review': ['Historical release delays and revisions', 'Metro geographic continuity', 'Paper ACS household/householder wording', 'Chronological sequence specification'],
    }
    (OUT / 'acquisition_summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == '__main__':
    main()
