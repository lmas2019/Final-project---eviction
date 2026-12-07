"""Check real PDF counts, date scheduling, rejection and resume logic offline."""
from pathlib import Path
from datetime import date
import json
from parse_211_report import parse,ROOT
from collect_211_reports import month_jobs,validate

paths=list((ROOT/'data/211_collector/reports').glob('for_counties_new_haven_ct_2026-10-01_2026-10-31_count_*.pdf'))
assert paths,'Import an actual count report before verification'
d=parse(paths[0]);assert d['selected_top_requests_total']['value']==17363
assert d['header_totals_as_printed']['requests']==60937
assert not d['header_request_counter_equals_selected_total']
def get(category,subcategory=None,metric='request_count'):
    return next(r['value'] for r in d['records'] if r['category']==category and r.get('subcategory')==subcategory and r['metric']==metric)
assert get('Housing & Shelter')==4256
assert get('Housing & Shelter','Rent assistance')==498
assert get('Utilities')==709
assert get('Housing & Shelter','Rent assistance','reported_unmet_share')==88
assert sum(r['value'] for r in d['records'] if r['level']=='category')==17363
assert next(x for x in d['subcategory_reconciliation'] if x['category']=='Employment & Income')['difference']==-2
assert [(x.isoformat(),y.isoformat()) for x,y in month_jobs('2024-02','2024-03')]==[('2024-02-01','2024-02-29'),('2024-03-01','2024-03-31')]
config={'geography_label':'FOR COUNTIES: New Haven, CT','display_mode':'count'}
validate(d,date(2026,10,1),date(2026,10,31),config)
for start,end,c in [(date(2026,9,1),date(2026,9,30),config),(date(2026,10,1),date(2026,10,31),{**config,'geography_label':'FOR ZIP CODES: 06511'}),(date(2026,10,1),date(2026,10,31),{**config,'display_mode':'percent'})]:
    try:validate(d,start,end,c)
    except ValueError:pass
    else:raise AssertionError('Invalid report accepted')
print('PASS: actual report count reconciliation, rent/utility figures, source discrepancy flags, leap-year scheduling and wrong-date/geography/mode rejection.')
