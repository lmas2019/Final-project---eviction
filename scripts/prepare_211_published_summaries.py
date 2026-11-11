"""Prepare visually verified public 211 summary figures; no time series implied.

Values transcribed from one-page UWGNH reports, checked against both extracted
text and rendered pages on 2026-11-10. Each PDF includes five category percentages
and a total. No category counts inferred from rounded percentages.
"""
from pathlib import Path
import hashlib
import json

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/lead_acquisition'
OUT=ROOT/'output/acquired_leads'
CATEGORIES=['Housing & Shelter','Mental Health & Addictions','Food','Employment & Income','Healthcare']
SOURCES=[
 ('UWGNH 12-town service area',0,51247,[38.9,22.1,10.1,7.3,5.5]),
 ('Connecticut Senate District 10',1,38200,[43.3,17.0,11.0,7.5,5.3]),
 ('Connecticut Senate District 11',2,37634,[43.5,17.8,10.8,7.0,5.1]),
]
records=[]
for geography,index,total,shares in SOURCES:
    path=RAW/f'211_uwgnh_report_{index}.pdf'
    meta=json.loads(path.with_suffix('.pdf.source.json').read_text(encoding='utf8'))
    assert path.read_bytes().startswith(b'%PDF')
    assert hashlib.sha256(path.read_bytes()).hexdigest()==meta['sha256']
    text=path.with_suffix('.txt').read_text(encoding='utf8')
    assert f'{total:,}' in text
    assert all(f'{value:.1f}%' in text for value in shares)
    common={'geography_as_reported':geography,'period_label':'2025','exact_period_dates_confirmed':False,'channels_as_reported':'call & web','retrieved_date':'2026-11-10','source_url':meta['url'],'source_file':path.name,'page':1,'geography_partition_confirmed':False,'model_ready':False}
    records.append({**common,'metric':'total_service_requests','category':'All categories','value':total,'unit':'requests'})
    for category,value in zip(CATEGORIES,shares):
        assert 0<=value<=100
        records.append({**common,'metric':'share_of_service_requests','category':category,'value':value,'unit':'percent'})
output={'status':'published_summary_snapshots_acquired_not_monthly_history',
 'note':'Transcribed public aggregate figures, not unique households, service receipt or observed tract data. Geographic attribution/deduplication and exact date windows require confirmation. Do not add district and regional totals, derive precise counts from rounded shares, or import as monthly model features.',
 'records':records}
(OUT/'211_published_2025_summaries.json').write_text(json.dumps(output,indent=2),encoding='utf8')
manifest=[]
for path in sorted(RAW.glob('211_*.source.json')):
    meta=json.loads(path.read_text(encoding='utf8'))
    if meta['status']=='retrieved':
        assert hashlib.sha256((RAW/meta['file']).read_bytes()).hexdigest()==meta['sha256']
    meta['numeric_time_series_acquired']=False
    meta['published_numeric_snapshot']=meta['file'] in {f'211_uwgnh_report_{i}.pdf' for i in range(3)}
    manifest.append(meta)
(OUT/'211_followup_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
assert len(records)==18
print('Verified and saved 18 published measurements across three 2025 summaries; no monthly or tract-level series acquired.')
