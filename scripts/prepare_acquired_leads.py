"""Audit acquired public aggregates and prepare research extracts, not model inputs.

No intervention recommendations, model fitting, individual records or zero filling.
"""
from pathlib import Path
import hashlib
import json
import zipfile
import xml.etree.ElementTree as ET
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / 'data/lead_acquisition'
OUT = ROOT / 'output/acquired_leads'
OUT.mkdir(parents=True, exist_ok=True)
def read(name):
    return json.loads((RAW / name).read_text(encoding='utf8'))
def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, allow_nan=False), encoding='utf8')
def export(name, frame):
    frame.to_csv(OUT / name, index=False)
base = pd.read_csv(ROOT / 'output/data_access_audit/new_haven_tract_indicators_acs2021.csv', dtype={'GEOID':str})
geoids = set(base.GEOID)
audit = {'as_of_date':'2026-11-10', 'model_ready':False, 'intervention_recommendations':False}

# Preserve provenance and distinguish successful HTTP transport from usable data.
manifest=[]
for path in sorted(RAW.glob('*.source.json')):
    entry=json.loads(path.read_text(encoding='utf8'))
    name=entry['file']; actual=RAW/name
    if entry['status']=='retrieved':
        assert actual.exists() and hashlib.sha256(actual.read_bytes()).hexdigest()==entry['sha256']
        entry['content_validation']='documentation_or_unclassified'
        if actual.suffix=='.json':
            obj=json.loads(actual.read_text(encoding='utf8'))
            entry['content_validation']='api_error' if isinstance(obj,dict) and 'error' in obj else 'parsed_json'
        if actual.suffix=='.xlsx':
            assert zipfile.is_zipfile(actual)
            entry['content_validation']='valid_zip_container'
    manifest.append(entry)
save('acquisition_manifest.json',manifest)

# City activity histories versus current district stocks are separate tables.
lci=read('lci_housing_code_aggregate.json')
monthly=[]; snapshots=[]
for key,obj in lci.items():
    if not isinstance(obj,dict) or 'labels' not in obj: continue
    assert len(obj['labels'])==len(obj['values']) and len(set(obj['labels']))==len(obj['labels'])
    if 'counts' in obj: assert len(obj['counts'])==len(obj['labels'])
    for i,(label,value) in enumerate(zip(obj['labels'],obj['values'])):
        row={'metric':key,'value':value,'source':'https://lci.city/api/data/housing-code','retrieved_date':'2026-11-10'}
        if '_by_month' in key or key.endswith('_trend'):
            row.update(month=label,geography='New Haven city',partial_month=label=='2026-11')
            if 'counts' in obj: row['underlying_records']=obj['counts'][i]
            monthly.append(row)
        else:
            row.update(category=label,geography='provider district' if 'district' in key else 'city status category')
            snapshots.append(row)
monthly=pd.DataFrame(monthly);snapshots=pd.DataFrame(snapshots)
assert not monthly.duplicated(['metric','month']).any()
assert monthly.value.ge(0).all() and snapshots.value.ge(0).all()
export('lci_city_monthly_activity.csv',monthly)
export('lci_current_district_and_status_snapshot.csv',snapshots)
audit['lci']={'monthly_rows':len(monthly),'monthly_metrics':monthly.metric.nunique(),'start':monthly.month.min(),'end':monthly.month.max(),'snapshot_rows':len(snapshots),'tract_history':False,'provenance_gate':'Public dashboard acquired; independent official City linkage remains to be confirmed. No address drilldown used.'}

# Monthly town-level recipients. Categories overlap; never sum all TOAs.
dss=pd.DataFrame(read('dss_new_haven_2023_2026.json'))
count_result=read('dss_new_haven_2023_2026_count.json')[0]
assert len(dss)==int(next(iter(count_result.values())))
assert dss.township.eq('New Haven').all()
dss['month_date']=pd.to_datetime(dict(year=dss.year.astype(int),month=dss.month.astype(int),day=1))
dss['source_count']=pd.to_numeric(dss['count'],errors='raise')
dss['suppressed_or_zero']=dss.source_count.eq(0)
dss['usable_count']=dss.source_count.mask(dss.suppressed_or_zero)
assert not dss.duplicated(['month_date','toa']).any()
assert dss.source_count.ge(0).all()
export('dss_new_haven_monthly_all_toa.csv',dss.drop(columns='count'))
# Exact cash/food TOAs; substring matching would accidentally include medical
# categories whose names mention cash assistance.
focus=dss[dss.toa.isin(['RC','SA','SS','TBA','TP01','TP09'])].copy()
changes=[]
for toa,group in focus.groupby('toa'):
    group=group.set_index('month_date').sort_index()
    complete=group.reindex(pd.date_range(dss.month_date.min(),dss.month_date.max(),freq='MS'))
    complete['toa']=toa
    complete['description']=group.description.iloc[0]
    complete['change_1month']=complete.usable_count-complete.usable_count.shift(1)
    complete['change_12months']=complete.usable_count-complete.usable_count.shift(12)
    complete['source_row_missing']=complete.source_count.isna()
    complete.index.name='month_date';changes.append(complete.reset_index())
focus=pd.concat(changes,ignore_index=True)
export('dss_new_haven_financial_benefit_trends.csv',focus.drop(columns='count',errors='ignore'))
audit['dss']={'rows':len(dss),'months':dss.month_date.nunique(),'start':str(dss.month_date.min().date()),'end':str(dss.month_date.max().date()),'toa_categories':dss.toa.nunique(),'focus_categories':focus[['toa','description']].drop_duplicates().to_dict('records'),'source_zero_suppressed_rows':int(dss.suppressed_or_zero.sum()),'note':'Town-level recipients, not households, applications or unmet need. Source uses zero for counts below five; masked in usable_count. TOAs overlap. Recent months revised for three months; historical release dates not reconstructed.'}

# New Census structural context, same vintage as the existing pilot.
acs=pd.DataFrame({'GEOID':sorted(geoids)})
for table in ['b25043','b25049','b25053','c16002']:
    selected=[]
    for chunk in pd.read_csv(RAW/f'acs2021_{table}.dat',sep='|',dtype=str,chunksize=20000):
        match=chunk[chunk.GEO_ID.str.removeprefix('1400000US').isin(geoids)].copy()
        if len(match): selected.append(match)
    frame=pd.concat(selected,ignore_index=True)
    frame['GEOID']=frame.GEO_ID.str.removeprefix('1400000US')
    assert set(frame.GEOID)==geoids and not frame.GEOID.duplicated().any()
    for col in frame:
        if col.startswith(('B','C')):frame[col]=pd.to_numeric(frame[col],errors='coerce').mask(lambda s:s<0)
    acs=acs.merge(frame.drop(columns='GEO_ID'),on='GEOID',validate='one_to_one')
export('acs2021_added_context_estimates_and_moes.csv',acs)
definitions={
 'renter_no_phone_share':(['B25043_E016'],'B25043_E011','Renter households without available telephone service'),
 'renter_householder_65plus_share':(['B25043_E015','B25043_E019'],'B25043_E011','Renter households with householder age 65+'),
 'renter_lacking_plumbing_share':(['B25049_E007'],'B25049_E005','Renter occupied housing lacking plumbing facilities'),
 'renter_lacking_complete_kitchen_share':(['B25053_E007'],'B25053_E005','Renter occupied housing lacking complete kitchen facilities'),
 'limited_english_household_share':(['C16002_E004','C16002_E007','C16002_E010','C16002_E013'],'C16002_E001','All households with limited English speaking status; not renter-only'),
}
features=acs[['GEOID']].copy()
for name,(nums,denom,label) in definitions.items():
    features[name]=acs[nums].sum(axis=1,min_count=len(nums))/acs[denom].where(acs[denom]>0)
    assert features[name].dropna().between(0,1).all()
export('acs2021_added_context_features.csv',features)
save('acs_added_context_definitions.json',{'period':'2017-2021','first_public_release':'2022-12-08','derived_ratio_moes_calculated':False,'definitions':{k:{'numerator':v[0],'denominator':v[1],'description':v[2]} for k,v in definitions.items()}})
audit['acs']={'tables':4,'tracts':len(acs),'estimate_columns':sum('_E' in c for c in acs),'named_context_measures':len(definitions),'missing_named':features.isna().sum().to_dict(),'note':'Static background, not current changes. Exact shells checked. Original MOEs retained; derived ratio MOEs not calculated.'}

# HUD public dictionary, parsed without modifying the original workbook.
ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
dictionary={}
with zipfile.ZipFile(RAW/'hud_chas_dictionary.xlsx') as archive:
    strings=[''.join(x.itertext()) for x in ET.fromstring(archive.read('xl/sharedStrings.xml'))]
    for row in ET.fromstring(archive.read('xl/worksheets/sheet1.xml')).findall('.//s:row',ns):
        values={}
        for cell in row.findall('s:c',ns):
            value=cell.find('s:v',ns)
            if value is not None:values[''.join(filter(str.isalpha,cell.attrib['r']))]=strings[int(value.text)] if cell.attrib.get('t')=='s' else value.text
        if values.get('A') and values.get('B'):dictionary[values['A']]=values['B']
save('hud_chas_field_dictionary.json',dictionary)
for rawname,outname,key,countname in [
 ('hud_chas_ct.json','hud_chas2016_2020_id_overlap','GEOID','hud_chas_ct_count.json'),
 ('hud_snapshot_ct.json','hud_subsidy2020_id_overlap','code',None),
]:
    data=read(rawname)
    assert 'error' not in data and not data.get('exceededTransferLimit',False)
    frame=pd.DataFrame([x['attributes'] for x in data['features']])
    if countname: assert len(frame)==read(countname)['count']
    assert not frame[key].duplicated().any()
    selected=frame[frame[key].isin(geoids)].copy()
    export(outname+'.csv',selected)
    if key=='GEOID':
        named=[c for c in selected if c.startswith(('T8_LE','T8_CB','AFF_AVAIL','RENT_DENOM','OWN_DENOM','SF_','LF_'))]
        export('hud_chas_context_review_subset.csv',selected[['GEOID','NAME']+named])
        save('hud_chas_context_review_labels.json',{c:dictionary.get(c,'Definition not present in downloaded dictionary; do not interpret automatically') for c in named})
    audit[outname]={'ct_rows':len(frame),'id_overlap_rows':len(selected),'missing_pilot_geoids':sorted(geoids-set(selected[key])),'fields':len(selected.columns),'automatic_model_join':False,'note':'ID overlap is not proof of unchanged tract boundaries. Older context only; verify vintage/geography, definitions and suppression before model use.'}

# Employer document index is not worker-residence or layoff-count data.
notices=[]
for year in [2023,2024,2025,2026]:
    data=read(f'warn_{year}_document_index.json')
    assert data['totalPages']<=1
    for row in data['blobItems']:
        notices.append({'year':year,'document_name':row['name'],'modified_date':row['modifiedDate'],'index_source':'https://dolpublicdocumentlibrary.ct.gov/CsblrCategory?prefix=%2Frapid_response%2Fwarn_documents'})
export('warn_public_document_inventory.csv',pd.DataFrame(notices))
audit['warn']={'documents':len(notices),'note':'Document inventory only. No workers affected or effective layoff dates extracted. Employer location is not employee residence. No private files or authenticated sessions accessed.'}
save('coverage_and_checks.json',audit)
print(json.dumps(audit,indent=2))
