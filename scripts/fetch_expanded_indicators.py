"""Acquire public aggregate candidate inputs, retaining source files and provenance.

This expands the research inventory, not a model feature-selection decision.
No credentials, browser sessions, personal records, or partner systems are used.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/expanded_sources'
OUT.mkdir(parents=True, exist_ok=True)
BASE = 'https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/data/5YRData/'
TABLES = ['b25064', 'b17017', 'b25032', 'b25014', 'b25004', 'b25034',
          'b22010', 'b19057', 'b25044', 'b11005', 'b07013', 'b25074']
SOURCES = {f'acs2021_{t}.dat': (BASE + f'acsdt5y2021-{t}.dat', 'pipe') for t in TABLES}
for label, sid in [('initial_claims', 'twvc-s7wy'), ('continued_claims', 'r83t-9bjm')]:
    SOURCES[f'{label}_metadata.json'] = (f'https://data.ct.gov/api/views/{sid}.json', 'json')
    SOURCES[f'{label}_all_towns.csv'] = (f'https://data.ct.gov/api/views/{sid}/rows.csv?accessType=DOWNLOAD', 'csv')
for label, code in [('unemployed', '04'), ('employed', '05'), ('labor_force', '06')]:
    series = 'LAUCT0952000000000' + code
    SOURCES[f'bls_city_{label}.json'] = (f'https://api.bls.gov/publicAPI/v2/timeseries/data/{series}?startyear=2017&endyear=2026', 'bls')
for geo in ['City', 'Zip', 'Metro']:
    SOURCES[f'zillow_{geo.lower()}_zori.csv'] = (f'https://files.zillowstatic.com/research/public_csvs/zori/{geo}_zori_uc_sfrcondomfr_sm_month.csv', 'csv')
SOURCES.update({
    'fred_ct_initial_claims_weekly.csv': ('https://fred.stlouisfed.org/graph/fredgraph.csv?id=CTICLAIMS', 'csv'),
    'fred_ct_continued_claims_weekly.csv': ('https://fred.stlouisfed.org/graph/fredgraph.csv?id=CTCCLAIMS', 'csv'),
    '211_public_index.html': ('https://ct.211counts.org/', 'html'),
    'hud_chas_index.html': ('https://www.huduser.gov/portal/datasets/cp.html', 'html'),
    'hud_subsidy_index.html': ('https://www.huduser.gov/portal/datasets/assthsg.html', 'html'),
})

def fetch(item):
    name, (url, kind) = item
    p = OUT / name
    meta = p.with_suffix(p.suffix + '.source.json')
    if p.exists() and p.stat().st_size > 0 and meta.exists():
        return {'file': name, 'status': 'cached', **json.loads(meta.read_text())}
    info = {'url': url, 'attempted_utc': datetime.now(timezone.utc).isoformat()}
    try:
        with urlopen(url, timeout=90) as response:
            content_type = response.headers.get('Content-Type', '')
            b = response.read()
        if not b.strip():
            raise ValueError('Empty response; not usable data or documentation')
        if kind in ['csv', 'pipe']:
            if b.lstrip().lower().startswith((b'<', b'<!')):
                raise ValueError('HTML response instead of data')
            delimiter = b',' if kind == 'csv' else b'|'
            if delimiter not in b.splitlines()[0]:
                raise ValueError('Expected delimited header')
        if kind in ['json', 'bls']:
            d = json.loads(b)
            if kind == 'bls':
                assert d.get('status') == 'REQUEST_SUCCEEDED'
                assert d['Results']['series'][0].get('data'), 'No series observations'
        p.write_bytes(b)
        info.update({'retrieved_utc': datetime.now(timezone.utc).isoformat(),
                     'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest(),
                     'content_type': content_type})
        meta.write_text(json.dumps(info, indent=2))
        return {'file': name, 'status': 'downloaded', **info}
    except Exception as exc:
        return {'file': name, 'status': 'failed', 'error': str(exc), **info}

if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(fetch, SOURCES.items()))
    (OUT / 'download_log.json').write_text(json.dumps(results, indent=2))
    for result in results:
        print(result['file'], result['status'], result.get('bytes', result.get('error')), flush=True)
