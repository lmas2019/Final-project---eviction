"""Fetch public aggregate sources for a feasibility audit, without credentials.

Run with network permission: .venv/Scripts/python.exe scripts/audit_data_access.py
Existing successful files are reused. National ACS source files are retained;
Connecticut extracts are derivative files, never substituted for the originals.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/access_audit'
OUT.mkdir(parents=True, exist_ok=True)
BASE = 'https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/'
SOURCES = {f'acs2021_{table}.dat': BASE + f'data/5YRData/acsdt5y2021-{table}.dat'
           for table in ['b25003', 'b25070', 'b19013', 'b23025']}
SOURCES.update({
    'acs2021_geography.txt': BASE + 'documentation/Geos20215YR.txt',
    'acs2021_shells.txt': BASE + 'documentation/ACS20215YR_Table_Shells.txt',
    'ct_2020_tract.zip': 'https://www2.census.gov/geo/tiger/GENZ2020/shp/cb_2020_09_tract_500k.zip',
    'ct_2020_place.zip': 'https://www2.census.gov/geo/tiger/GENZ2020/shp/cb_2020_09_place_500k.zip',
    'ets_dictionary.xlsx': 'https://eviction-lab-data-downloads.s3.amazonaws.com/ets/data_dictionary_weekly_monthly.xlsx',
    'ets_methods.html': 'https://dev.evictionlab.org/eviction-tracking/methods/',
    'ets_download_page.html': 'https://dev.evictionlab.org/eviction-tracking/get-the-data/',
    'ctdata_methodology.html': 'https://www.ctdata.org/evictions-report-2024',
    'bls_city_unemployment_catalog_attempt.json': 'https://api.bls.gov/publicAPI/v2/timeseries/data/LAUCT095200000000003?startyear=2017&endyear=2026&catalog=true',
    'bls_area_metadata.txt': 'https://downloadt.bls.gov/pub/time.series/la/la.area',
    'bls_series_metadata.txt': 'https://downloadt.bls.gov/pub/time.series/la/la.series',
    'ets_refreshed_monthly.csv': 'https://dev.evictionlab.org/uploads/connecticut_monthly_2020_2021.csv',
    'ctdata_current_config.js': 'https://evictionmap.ctdata.org/js/config.js',
})

def fetch(item):
    name, url = item
    path = OUT / name
    meta = path.with_suffix(path.suffix + '.source.json')
    if path.exists() and meta.exists():
        return {'file': name, 'status': 'cached', **json.loads(meta.read_text())}
    try:
        with urlopen(url, timeout=90) as response:
            content_type = response.headers.get('Content-Type', '')
            b = response.read()
        if name.endswith(('.dat', '.txt')) and b.lstrip().lower().startswith(b'<'):
            raise ValueError('HTML response instead of tabular data')
        if name.endswith(('.zip', '.xlsx')) and not b.startswith(b'PK'):
            raise ValueError('Expected ZIP container signature')
        info = {'url': url, 'retrieved_utc': datetime.now(timezone.utc).isoformat(),
                'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest(),
                'content_type': content_type}
        path.write_bytes(b)
        meta.write_text(json.dumps(info, indent=2))
        return {'file': name, 'status': 'downloaded', **info}
    except Exception as exc:
        return {'file': name, 'url': url, 'status': 'failed', 'error': str(exc)}

if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(fetch, SOURCES.items()))
    (OUT / 'access_log.json').write_text(json.dumps(results, indent=2))
    for r in results:
        print(r['file'], r['status'], r.get('bytes', r.get('error')))
