"""Acquire missing annual renter-exposure estimates without altering model inputs."""
from pathlib import Path
from urllib.request import urlopen
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/denominator_review'
OUT=ROOT/'output/denominator_alert_review_v1'
RELEASES={2021:'2022-12-08',2022:'2023-12-07',2023:'2024-12-12',2024:'2026-01-29'}


def acquire(year):
    RAW.mkdir(parents=True,exist_ok=True)
    path=RAW/f'acs{year}_b25003.dat'
    url=f'https://www2.census.gov/programs-surveys/acs/summary_file/{year}/table-based-SF/data/5YRData/acsdt5y{year}-b25003.dat'
    meta=path.with_suffix('.dat.source.json')
    if not (path.exists() and meta.exists()):
        temporary=path.with_suffix('.partial')
        with urlopen(url,timeout=60) as response,temporary.open('wb') as handle:
            while chunk:=response.read(1024*1024):handle.write(chunk)
        assert temporary.read_bytes()[:100].startswith(b'GEO_ID|'), 'Unexpected response content'
        temporary.replace(path)
        meta.write_text(json.dumps({'url':url,'retrieved_utc':datetime.now(timezone.utc).isoformat(),
            'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()},indent=2))
    assert hashlib.sha256(path.read_bytes()).hexdigest()==json.loads(meta.read_text())['sha256']
    return path


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    registry=pd.read_csv(ROOT/'output/county_replication_audit/county_tract_to_labor_area.csv',dtype=str)
    targets={'1400000US'+row.GEOID_2024:row.GEOID for row in registry.itertuples()}
    paths=list(ThreadPoolExecutor(max_workers=2).map(acquire,[2022,2023]))
    frames=[]
    for year in [2021,2022,2023,2024]:
        if year in [2021,2024]:
            frame=pd.read_csv(ROOT/f'output/county_replication_audit/county_198tracts_eight_acs_counts_{year}.csv',dtype={'GEOID':str})[['GEOID','renter_households','renter_households_moe90']]
        else:
            path=paths[[2022,2023].index(year)]
            parts=[]
            for chunk in pd.read_csv(path,sep='|',dtype=str,usecols=['GEO_ID','B25003_E003','B25003_M003'],chunksize=50000):
                part=chunk[chunk.GEO_ID.isin(targets)].copy()
                if len(part):parts.append(part)
            frame=pd.concat(parts,ignore_index=True)
            assert len(frame)==198 and frame.GEO_ID.nunique()==198
            frame['GEOID']=frame.GEO_ID.map(targets)
            frame=frame.rename(columns={'B25003_E003':'renter_households','B25003_M003':'renter_households_moe90'})[['GEOID','renter_households','renter_households_moe90']]
            for column in ['renter_households','renter_households_moe90']:
                frame[column]=pd.to_numeric(frame[column],errors='raise').mask(lambda x:x<0)
        frame['acs_year']=year
        frame['acs_period']=f'{year-4}-{year}'
        frame['public_release']=RELEASES[year]
        frames.append(frame)
    result=pd.concat(frames,ignore_index=True)
    assert len(result)==792 and not result.duplicated(['GEOID','acs_year']).any()
    assert result[['renter_households','renter_households_moe90']].notna().all().all()
    result.to_csv(OUT/'renter_estimates_2021_2024.csv',index=False)
    schedules={str(y):{'date':RELEASES[y],
        'source':f'https://www.census.gov/programs-surveys/acs/news/data-releases/{y}/release-schedule.html'} for y in [2022,2023,2024]}
    (OUT/'release_dates.json').write_text(json.dumps(schedules,indent=2))
    print(result[result.GEOID=='09009180602'].to_string(index=False))
    print('Acquired all four annual snapshots for',result.GEOID.nunique(),'tracts.')


if __name__=='__main__':main()
