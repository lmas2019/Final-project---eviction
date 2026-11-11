"""Public unauthenticated source acquisition; preserve bytes and provenance."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlsplit, urlunsplit
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/lead_acquisition'
OUT.mkdir(parents=True, exist_ok=True)

def fetch(item):
    name, url = item
    path = OUT / name
    stamp = datetime.now(timezone.utc).isoformat()
    info = dict(file=name, url=url, attempted_utc=stamp)
    try:
        with urlopen(Request(url, headers={'User-Agent': 'HousingResearchPilot/1.0'}), timeout=45) as response:
            data = response.read()
            final = urlsplit(response.url)
            # Public file hosts can generate ephemeral signed redirects. Keep
            # the stable request URL and strip redirect query strings from logs.
            info.update(final_url=urlunsplit((final.scheme, final.netloc, final.path, '', '')), content_type=response.headers.get('Content-Type'))
        if not data.strip():
            raise ValueError('Empty response')
        path.write_bytes(data)
        info.update(status='retrieved', bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), retrieved_utc=datetime.now(timezone.utc).isoformat())
    except Exception as exc:
        info.update(status='failed', error=str(exc))
    (OUT / (name + '.source.json')).write_text(json.dumps(info, indent=2), encoding='utf8')
    return info

if __name__ == '__main__':
    sources = json.loads(Path(sys.argv[1]).read_text(encoding='utf8'))
    with ThreadPoolExecutor(max_workers=4) as pool:
        for result in pool.map(fetch, sources.items()):
            print(json.dumps(result), flush=True)
