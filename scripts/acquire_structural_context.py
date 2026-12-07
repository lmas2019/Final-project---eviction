"""Acquire official 2021 ACS tables and prepare four structural indicators. No model refit."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
from datetime import datetime, timezone
import hashlib,json
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/structural_context';OUT=ROOT/'output/structural_context'
RAW.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
base=pd.read_csv(ROOT/'output/data_access_audit/new_haven_tract_indicators_acs2021.csv',dtype={'GEOID':str})
geoids=set(base.GEOID)
def fetch(table):
 path=RAW/f'acs2021_{table}.dat'
 url=f'https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/data/5YRData/acsdt5y2021-{table}.dat'
 if not path.exists():
  temp=path.with_suffix('.partial')
  with urlopen(url,timeout=120) as response,temp.open('wb') as f:
   first=response.read(1024)
   if first.lstrip().startswith(b'<'):raise ValueError('HTML instead of table')
   f.write(first)
   while chunk:=response.read(1024*1024):f.write(chunk)
  temp.replace(path)
  h=hashlib.sha256()
  with path.open('rb') as f:
   while chunk:=f.read(1024*1024):h.update(chunk)
  path.with_suffix('.source.json').write_text(json.dumps({'url':url,'retrieved_utc':datetime.now(timezone.utc).isoformat(),'sha256':h.hexdigest(),'bytes':path.stat().st_size,'period':'2017-2021','geography':'national original; extract selects 32 existing pilot tracts'},indent=2))
 pieces=[]
 for chunk in pd.read_csv(path,sep='|',dtype=str,chunksize=20000):
  chunk['GEOID']=chunk.GEO_ID.str.removeprefix('1400000US')
  part=chunk[chunk.GEOID.isin(geoids)]
  if len(part):pieces.append(part)
 selected=pd.concat(pieces,ignore_index=True)
 assert set(selected.GEOID)==geoids and not selected.GEOID.duplicated().any()
 for c in selected:
  if c.startswith('B'):selected[c]=pd.to_numeric(selected[c],errors='coerce').mask(lambda x:x<0)
 selected.to_csv(OUT/f'{table}_pilot_estimates_and_moes.csv',index=False)
 print(table,'acquired',path.stat().st_size,'bytes',len(selected),'tracts',flush=True)
 return selected.drop(columns='GEO_ID')
with ThreadPoolExecutor(max_workers=2) as pool:
 tables=list(pool.map(fetch,['b15003','b17001']))
for frame in tables:base=base.merge(frame,on='GEOID',validate='one_to_one')
out=base[['GEOID']].copy()
def ratio(name,nums,den):
 out[name]=base[nums].sum(axis=1,min_count=len(nums))/base[den].where(base[den]>0)
 assert out[name].between(0,1).all()
ratio('person_poverty_share',['B17001_E002'],'B17001_E001')
ratio('acs_unemployment_share',['B23025_E005'],'B23025_E003')
ratio('renter_share_occupied_units',['B25003_E003'],'B25003_E001')
# B15003 categories 002-016: no schooling through grade 12 without diploma.
ratio('less_than_high_school_share_age25plus',[f'B15003_E{i:03}' for i in range(2,17)],'B15003_E001')
out['acs_period']='2017-2021';out['model_ready']=False
out.to_csv(OUT/'pilot_four_structural_indicators_acs2021.csv',index=False)
base.to_csv(OUT/'pilot_source_cells_with_moes_acs2021.csv',index=False)
# Cross-check independently acquired cells against official originals already in project.
assert (base.B23025_E005/base.B23025_E003-base.unemployment_share_acs).abs().max()<1e-10
assert (base.B25003_E003-base.renter_households).abs().max()==0
assert len(out)==32
print(out.drop(columns=['model_ready','acs_period']).describe().to_string(),flush=True)
(OUT/'manifest.json').write_text(json.dumps({'tracts':len(out),'missing_indicator_cells':int(out.iloc[:,1:5].isna().sum().sum()),'period':'2017-2021','release_vintage':2021,'definitions':{'person_poverty_share':'B17001_E002/B17001_E001; persons for whom poverty status is determined','acs_unemployment_share':'B23025_E005/B23025_E003; civilian labor force age 16+','renter_share_occupied_units':'B25003_E003/B25003_E001; occupied housing units, NOT all housing units','less_than_high_school_share_age25plus':'sum B15003_E002..E016 / B15003_E001; persons age 25+'},'moes':'Original source-cell 90% MOEs retained; derived-ratio MOEs not computed.','model_change':'No refit; release-date and feature-selection review required.','refresh':'Annual release of overlapping 5-year period estimates; not monthly measurements.','211_match':'Conceptually comparable only; exact 211 source vintage/universes not verified.'},indent=2))
