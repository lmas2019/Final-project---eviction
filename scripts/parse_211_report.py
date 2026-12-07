"""Parse public 211 detail reports without estimating counts from percentages."""
from pathlib import Path
from datetime import datetime
import hashlib,json,re,sys
import pymupdf

ROOT=Path(__file__).resolve().parents[1]
PERCENT=re.compile(r'^(?:<\d+(?:\.\d+)?|\d+(?:\.\d+)?)%$')
COUNT=re.compile(r'^\d{1,3}(?:,\d{3})*$|^\d+$')

def measure(token):
    if PERCENT.fullmatch(token):
        return {'display':token,'unit':'percent','value':None if token.startswith('<') else float(token[:-1]),'upper_bound_exclusive':float(token[1:-1]) if token.startswith('<') else None,'rounded':True}
    if COUNT.fullmatch(token):return {'display':token,'unit':'requests','value':int(token.replace(',','')),'rounded':False}
    raise ValueError(f'Unexpected numeric token: {token}')

def parse(path):
    path=Path(path);data=path.read_bytes();doc=pymupdf.open(stream=data,filetype='pdf')
    pages=[re.sub(r'([A-Z][a-z]{2,3} \d{2}, \d{4})\s+to\s+([A-Z][a-z]{2,3} \d{2},\s*\d{4})', lambda m: ' '.join(m.group(0).split()), p.get_text()) for p in doc];first=[x.strip() for x in pages[0].splitlines() if x.strip()]
    dates=next(x for x in first if re.fullmatch(r'[A-Z][a-z]{2,3} \d{2}, \d{4} to [A-Z][a-z]{2,3} \d{2}, \d{4}',x))
    start,end=[datetime.strptime(x.replace('Sept ', 'Sep '),'%b %d, %Y').date().isoformat() for x in dates.split(' to ')]
    geography=next(x for x in first if x.startswith('FOR '))
    header={name:int(next(x for x in first if x.startswith(prefix)).removeprefix(prefix).replace(',','')) for name,prefix in [('calls','TOTAL CALLS '),('requests','TOTAL REQUESTS ')]}
    records=[];page_totals={};selected_total=None
    for number,text in enumerate(pages,start=1):
        if not text.strip():continue
        ls=[x.strip() for x in text.splitlines() if x.strip()]
        if dates not in ls or geography not in ls:raise ValueError('Inconsistent page date/geography')
        for name,prefix in [('calls','TOTAL CALLS '),('requests','TOTAL REQUESTS ')]:
            if f'{prefix}{header[name]:,}' not in ls:raise ValueError('Inconsistent header counters')
        body=ls[ls.index(geography)+1:]
        numeric=lambda s:bool(PERCENT.fullmatch(s) or COUNT.fullmatch(s))
        if number==1:
            label=[]
            for token in body[1:]:
                if numeric(token):
                    category=' '.join(label);label=[];m=measure(token)
                    if category=='Total for top requests':selected_total=m
                    else:records.append({'page':number,'category':category,'level':'category','metric':'request_count' if m['unit']=='requests' else 'request_share',**m})
                else:label.append(token)
            if label:raise ValueError('Unparsed category label')
        else:
            i=next(i for i,x in enumerate(body) if numeric(x));category=' '.join(body[:i]);page_totals[category]=measure(body[i])
            rest=body[body.index('UNMET')+1:];label=[];j=0
            while j<len(rest):
                if numeric(rest[j]):
                    if not label or j+1>=len(rest) or not PERCENT.fullmatch(rest[j+1]):raise ValueError('Unexpected subcategory layout')
                    value=measure(rest[j]);unmet=measure(rest[j+1]);subcategory=' '.join(label)
                    records.append({'page':number,'category':category,'subcategory':subcategory,'level':'subcategory','metric':'request_count' if value['unit']=='requests' else 'within_category_share',**value})
                    records.append({'page':number,'category':category,'subcategory':subcategory,'level':'subcategory','metric':'reported_unmet_share',**unmet})
                    j+=2;label=[]
                else:label.append(rest[j]);j+=1
            if label:raise ValueError('Unparsed subcategory label')
    top=[r for r in records if r['level']=='category']
    if len(top)!=13:raise ValueError(f'Expected 13 top categories, got {len(top)}')
    keys=[(r['category'],r.get('subcategory'),r['metric']) for r in records]
    if len(set(keys))!=len(keys):raise ValueError('Duplicate measure keys')
    count_mode=all(r['unit']=='requests' for r in top)
    if any((r['unit']=='requests')!=count_mode for r in top):raise ValueError('Mixed category display modes')
    if selected_total is None:raise ValueError('Missing selected-category total')
    subcategory_checks=[]
    if count_mode:
        if sum(r['value'] for r in top)!=selected_total['value']:raise ValueError('Category total reconciliation failed')
        for r in top:
            if page_totals.get(r['category'],{}).get('value')!=r['value']:raise ValueError('Category/page total mismatch')
            children=[c['value'] for c in records if c['category']==r['category'] and c['level']=='subcategory' and c['metric']=='request_count']
            subcategory_checks.append({'category':r['category'],'category_count':r['value'],'subcategory_sum':sum(children),'difference':sum(children)-r['value']})
    return {'source_file':str(path),'sha256':hashlib.sha256(data).hexdigest(),'period_start':start,'period_end':end,'geography_label':geography,'display_mode':'count' if count_mode else 'percent','header_totals_as_printed':header,'selected_top_requests_total':selected_total,'header_request_counter_equals_selected_total':header['requests']==selected_total['value'] if count_mode else None,'count_reconciliation_passed':count_mode,'subcategory_reconciliation':subcategory_checks,'all_subcategories_reconcile':all(x['difference']==0 for x in subcategory_checks) if count_mode else None,'records':records,'model_ready':False,'notes':['Counts are requests, not unique households or assistance receipt.','Geography is retained verbatim; no county or ZIP values assigned to tracts.','UNMET percentage is rounded and source-defined; no unmet counts inferred.','Header counters and selected report totals are separate; header geography is unconfirmed.','Category totals reconcile to the printed selected total; subcategory differences are retained as source-quality flags, never repaired or redistributed.']}

def archive_import(path):
    result=parse(path);raw=ROOT/'data/211_collector/reports';out=ROOT/'output/211_collector/parsed'
    raw.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
    slug=re.sub(r'[^a-zA-Z0-9]+','_',result['geography_label']).strip('_').lower()
    stem=f'{slug}_{result["period_start"]}_{result["period_end"]}_{result["display_mode"]}_{result["sha256"][:10]}'
    dest=raw/(stem+'.pdf')
    if not dest.exists():dest.write_bytes(Path(path).read_bytes())
    result['source_file']=str(dest.relative_to(ROOT))
    target=out/(stem+'.json');target.write_text(json.dumps(result,indent=2),encoding='utf8')
    return target,result

if __name__=='__main__':
    target,result=archive_import(sys.argv[1]);print(json.dumps({'extract':str(target),'mode':result['display_mode'],'geography':result['geography_label'],'selected_total':result['selected_top_requests_total'],'records':len(result['records']),'reconciled':result['count_reconciliation_passed']},indent=2))
