"""Optional refresh of public aggregate inputs; changes the data vintage."""
import csv
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/raw'
RAW.mkdir(parents=True, exist_ok=True)

def fetch(url):
    with urlopen(url, timeout=60) as response:
        return response.read()

def save_meta(path, url, original, transformation):
    path.write_text(json.dumps({
        'url': url, 'retrieved_utc': datetime.now(timezone.utc).isoformat(),
        'source_sha256': hashlib.sha256(original).hexdigest(),
        'source_bytes': len(original), 'transformation': transformation,
    }, indent=2))

# Dated CTData URL fixes the published snapshot, if it remains available.
url = 'https://evictionmap.ctdata.org/data/map-data-2026-10-06.csv'
b = fetch(url)
reader = csv.DictReader(io.StringIO(b.decode('utf-8-sig')))
fields = ['FileDate', 'geo', 'geoType', 'nFilings']
assert set(fields).issubset(reader.fieldnames), 'Unexpected source schema'
rows = [{k: r[k] for k in fields} for r in reader if r['geoType'] == 't' and r['geo'] == 'New Haven']
assert rows, 'No city data found'
with (RAW / 'new_haven_daily_ctdata.csv').open('w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
save_meta(RAW / 'new_haven_daily_ctdata.source.json', url, b, 'Selected New Haven town and four aggregate fields; no case-level data retained')

url = 'https://dev.evictionlab.org/uploads/connecticut_monthly_2020_2021.csv'
b = fetch(url)
assert b.startswith(b'type,'), 'Unexpected monthly response; refusing to save'
(RAW / 'connecticut_monthly.csv').write_bytes(b)
save_meta(RAW / 'connecticut_monthly.source.json', url, b, 'None; complete aggregate CSV')
print('Saved aggregate inputs and provenance. Re-running analysis may change results if the source revised its files.')
