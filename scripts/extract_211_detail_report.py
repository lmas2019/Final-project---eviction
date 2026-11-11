"""Archive a user-exported 211 PDF and extract literal percentage observations.

Run with Python containing pymupdf. No request counts inferred from rounded shares.
"""
from pathlib import Path
from datetime import datetime
import hashlib,json,re,sys
import pymupdf

ROOT=Path(__file__).resolve().parents[1]
raw=ROOT/'data/lead_acquisition';out=ROOT/'output/acquired_leads'
src=Path(sys.argv[1]);data=src.read_bytes();digest=hashlib.sha256(data).hexdigest()
doc=pymupdf.open(stream=data,filetype='pdf');pages=[p.get_text() for p in doc]
percent=re.compile(r'^(?:<\d+(?:\.\d+)?|\d+(?:\.\d+)?)%$')
def lines(t):return [x.strip() for x in t.splitlines() if x.strip()]
first=lines(pages[0]);date=next(x for x in first if ' to ' in x)
start,end=[datetime.strptime(x,'%b %d, %Y').date().isoformat() for x in date.split(' to ')]
geography=next(x for x in first if x.startswith('FOR '))
assert geography=='FOR COUNTIES: New Haven, CT','Review changed geographic selector before extraction'
header={name:int(next(x for x in first if x.startswith(prefix)).removeprefix(prefix).replace(',','')) for name,prefix in [('calls','TOTAL CALLS '),('requests','TOTAL REQUESTS ')]}
dest=raw/f'211_new_haven_county_{start}_to_{end}.pdf'
if dest.exists():assert hashlib.sha256(dest.read_bytes()).hexdigest()==digest,'Preserve differing source version'
else:dest.write_bytes(data)
source={'source':'User export from ct.211counts.org','source_file':str(src),'sha256':digest,'bytes':len(data),'geography_label':geography,'period_start':start,'period_end':end}
dest.with_suffix('.pdf.source.json').write_text(json.dumps(source,indent=2),encoding='utf8')
def val(s):return {'display':s,'value_percent':None if s.startswith('<') else float(s[:-1]),'upper_bound_percent_exclusive':float(s[1:-1]) if s.startswith('<') else None,'rounded':True}
records=[]
for page_no,t in enumerate(pages,start=1):
    if not t.strip():continue
    ls=lines(t);assert date in ls and geography in ls
    for name,prefix in [('calls','TOTAL CALLS '),('requests','TOTAL REQUESTS ')]:assert f'{prefix}{header[name]:,}' in ls
    body=ls[ls.index(geography)+1:]
    if page_no==1:
        label=[]
        for token in body[1:]:
            if percent.fullmatch(token):
                category=' '.join(label);label=[]
                if category!='Total for top requests':records.append({'page':page_no,'level':'top_category','category':category,'metric':'share_of_requests',**val(token)})
            else:label.append(token)
    else:
        i=next(i for i,x in enumerate(body) if percent.fullmatch(x));category=' '.join(body[:i]);rest=body[body.index('UNMET')+1:];label=[];j=0
        while j<len(rest):
            if percent.fullmatch(rest[j]):
                assert label and j+1<len(rest) and percent.fullmatch(rest[j+1])
                for metric,token in [('share_within_category',rest[j]),('reported_unmet_percent',rest[j+1])]:
                    records.append({'page':page_no,'level':'subcategory','category':category,'subcategory':' '.join(label),'metric':metric,**val(token)})
                label=[];j+=2
            else:label.append(rest[j]);j+=1
        assert not label
assert len([r for r in records if r['level']=='top_category'])==13
assert len({(r['category'],r.get('subcategory'),r['metric']) for r in records})==len(records)
result={**source,'header_totals_as_printed':header,'header_totals_county_scope_independently_confirmed':False,'monthly_history':False,'model_ready':False,'notes':['Literal rounded percentages; no exact category counts inferred.','Top-category, within-category and UNMET percentages have separate denominators.','Single observation window; exact headline-counter geography/channel definitions unconfirmed.','County context only, not city/tract observations. UNMET is a source label, not verified assistance outcomes.'], 'records':records}
output=out/f'211_county_{start}_to_{end}_extract.json';output.write_text(json.dumps(result,indent=2),encoding='utf8')
dest.with_suffix('.pdf.txt').write_text('\n\n'.join(f'PAGE {i+1}\n{t}' for i,t in enumerate(pages)),encoding='utf8')
print(json.dumps({'output':str(output),'geography':geography,'start':start,'end':end,'header_totals_as_printed':header,'percentage_observations':len(records),'sha256':digest},indent=2))
