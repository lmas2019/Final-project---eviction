"""Verify county-wide tract, filing and ACS coverage for the MARTIAN adaptation."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import io
import json
import zipfile
from urllib.request import urlopen
from datetime import datetime, timezone
import pandas as pd
import shapefile
from shapely.geometry import shape

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/county_replication_audit'
OUT.mkdir(parents=True, exist_ok=True)


def geometries(path):
    with zipfile.ZipFile(path) as archive:
        stem = next(name[:-4] for name in archive.namelist() if name.endswith('.shp'))
        reader = shapefile.Reader(**{ext: io.BytesIO(archive.read(stem+'.'+ext)) for ext in ['shp','shx','dbf']})
        return [(record.record.as_dict(), shape(record.shape.__geo_interface__)) for record in reader.iterShapeRecords()]


def extract(path, targets):
    pieces = []
    for chunk in pd.read_csv(path, sep='|', dtype=str, chunksize=20000):
        part = chunk[chunk.GEO_ID.isin(targets)].copy()
        if len(part):
            pieces.append(part)
    result = pd.concat(pieces, ignore_index=True)
    assert set(result.GEO_ID) == set(targets) and not result.GEO_ID.duplicated().any(), path.name
    for column in result.columns:
        if column.startswith('B'):
            result[column] = pd.to_numeric(result[column], errors='coerce').mask(lambda x: x < 0)
    return result


def features(frame):
    result = frame[['GEOID']].copy()
    result['renter_households'] = frame.B25003_E003
    result['renter_households_moe90'] = frame.B25003_M003
    result['rent_burden_30plus_count'] = frame[[f'B25070_E{i:03}' for i in range(7,11)]].sum(axis=1,min_count=4)
    result['renter_zero_negative_household_income_count'] = frame.B25106_E045
    result['poor_families_ssi_cash_assistance_count'] = frame[['B17015_E'+i for i in ['005','008','013','016','020','023']]].sum(axis=1,min_count=6)
    for name,cell in [('below_high_school','008'),('high_school','009'),('some_college_associate','010'),('bachelor_plus','011')]:
        result['renter_householder_education_'+name+'_count'] = frame['B25013_E'+cell]
    numeric = result.drop(columns=['GEOID','renter_households_moe90'])
    assert numeric.notna().all().all() and numeric.ge(0).all().all()
    assert result.filter(like='renter_householder_education_').sum(axis=1).eq(result.renter_households).all()
    return result


def acs_version(year, crosswalk):
    tables=['b25003','b25070','b25013','b25106','b17015']
    paths=[]
    for table in tables:
        if year==2021:
            folder='data/access_audit' if table in ['b25003','b25070'] else 'data/martian_inputs'
            paths.append(ROOT/folder/f'acs2021_{table}.dat')
        else:
            paths.append(ROOT/'data/zip_denominators/acs2024_b25003.dat' if table=='b25003' else ROOT/'data/acs_refresh'/f'acs2024_5y_{table}.dat')
    key = 'GEOID' if year==2021 else 'GEOID_2024'
    targets = ['1400000US'+geoid for geoid in crosswalk[key]]
    with ThreadPoolExecutor(max_workers=2) as pool:
        extracted=list(pool.map(lambda path:extract(path,targets),paths))
    combined=extracted[0]
    for frame in extracted[1:]:
        combined=combined.merge(frame,on='GEO_ID',validate='one_to_one')
    combined=combined.copy()
    combined[key]=combined.GEO_ID.str[-11:]
    combined=crosswalk[['GEOID','GEOID_2024']].merge(combined.drop(columns='GEOID') if key!='GEOID' and 'GEOID' in combined else combined,on=key,validate='one_to_one')
    prepared=features(combined)
    prepared['acs_period']='2017-2021' if year==2021 else '2020-2024'
    prepared.to_csv(OUT/f'county_198tracts_eight_acs_counts_{year}.csv',index=False)
    combined.to_csv(OUT/f'county_198tracts_acs_source_cells_with_moes_{year}.csv',index=False)
    print(f'Checked {year} ACS: {len(prepared)} tracts, eight complete features',flush=True)
    return prepared


def main():
    old_shapes=geometries(ROOT/'data/county_replication_audit/tl_2020_09_tract.zip')
    county=[(properties,geometry) for properties,geometry in old_shapes if properties['GEOID'].startswith('09009')]
    inventory=pd.DataFrame([properties for properties,_ in county])
    inventory['land_area_m2']=pd.to_numeric(inventory.ALAND)
    inventory['water_only']=inventory.land_area_m2.eq(0)
    city=set(pd.read_csv(ROOT/'output/data_access_audit/new_haven_tract_indicators_acs2021.csv',dtype={'GEOID':str}).GEOID)
    inventory['in_existing_city_sample']=inventory.GEOID.isin(city)
    assert len(inventory)==199 and inventory.in_existing_city_sample.sum()==32
    land=inventory[~inventory.water_only].copy()
    new_shapes=geometries(ROOT/'data/acs_refresh/cb_2024_09_tract_500k.zip')
    relation=pd.read_csv(ROOT/'data/acs_refresh/acs22_cousub22_tract22_st09.txt',sep='|',dtype=str,encoding='utf-8-sig')
    mapping=[]
    for properties,geometry in county:
        if int(properties['ALAND'])==0:
            continue
        candidates=[(new,geom) for new,geom in new_shapes if new['GEOID'][-6:]==properties['GEOID'][-6:] and geom.intersects(geometry)]
        assert candidates,properties['GEOID']
        new,geom=max(candidates,key=lambda item:item[1].intersection(geometry).area)
        match=relation[relation.GEOID_TRACT_22.eq(new['GEOID'])]
        assert len(match)>0
        overlap=geom.intersection(geometry).area
        mapping.append({'GEOID':properties['GEOID'],'GEOID_2024':new['GEOID'],
            'planning_region_code':new['GEOID'][:5],
            'towns':'; '.join(sorted(match.NAMELSAD_COUSUB_22.unique())),
            'old_polygon_overlap_approx':overlap/geometry.area,
            'new_polygon_overlap_approx':overlap/geom.area})
    crosswalk=pd.DataFrame(mapping)
    assert len(crosswalk)==198 and not crosswalk.GEOID_2024.duplicated().any()
    relation_path = ROOT/'data/county_replication_audit/acs22_cousub22_blkgrp20_st09.txt'
    relation_url = 'https://www2.census.gov/geo/docs/maps-data/data/rel2022/acs22_cousub22_blkgrp20_st09.txt'
    if not relation_path.exists():
        with urlopen(relation_url, timeout=60) as response:
            content = response.read()
        relation_path.write_bytes(content)
        relation_path.with_suffix('.source.json').write_text(json.dumps({'url':relation_url,
            'retrieved_utc':datetime.now(timezone.utc).isoformat(),'sha256':hashlib.sha256(content).hexdigest()},indent=2))
    old_groups = pd.read_csv(relation_path,sep='|',dtype=str,encoding='utf-8-sig')
    old_groups['old_tract'] = old_groups.GEOID_BLKGRP_20.str[:11]
    old_groups['new_region'] = old_groups.GEOID_COUSUB_22.str[:5]
    selected_groups = old_groups[old_groups.old_tract.isin(crosswalk.GEOID)].copy()
    selected_groups['land_part_m2'] = pd.to_numeric(selected_groups.AREALAND_PART)
    region_parts = selected_groups.groupby(['old_tract','new_region'],as_index=False).land_part_m2.sum()
    region_parts['land_share'] = region_parts.land_part_m2 / region_parts.groupby('old_tract').land_part_m2.transform('sum')
    region_parts.to_csv(OUT/'official_old_tract_to_planning_region_land_parts.csv',index=False)
    official = region_parts.sort_values('land_share',ascending=False).drop_duplicates('old_tract').set_index('old_tract')
    assert len(official)==198 and official.land_share.gt(.9999).all()
    assert all(official.at[row.GEOID,'new_region']==row.planning_region_code for row in crosswalk.itertuples())
    crosswalk['official_2020_blockgroup_to_2022_region_verified'] = True
    crosswalk['cartographic_overlap_below_95pct']=crosswalk[['old_polygon_overlap_approx','new_polygon_overlap_approx']].min(axis=1)<.95
    crosswalk.to_csv(OUT/'county_2020_to_2024_tract_mapping.csv',index=False)
    inventory=inventory.merge(crosswalk,on='GEOID',how='left',validate='one_to_one')

    filings=pd.read_csv(ROOT/'data/raw/connecticut_monthly.csv',dtype={'GEOID':str})
    filings=filings[filings.GEOID.isin(inventory.GEOID)].copy()
    filings['month']=pd.to_datetime(filings.month,format='%m/%Y')
    filings['filings_2020']=pd.to_numeric(filings.filings_2020,errors='raise')
    assert not filings.duplicated(['GEOID','month']).any()
    assert filings.filings_2020.notna().all() and filings.filings_2020.ge(0).all()
    included=filings[filings.month.le('2026-09-01')].copy()
    expected=pd.MultiIndex.from_product([sorted(inventory.GEOID),pd.date_range('2020-01-01','2026-09-01',freq='MS')])
    actual=pd.MultiIndex.from_frame(included[['GEOID','month']])
    assert len(expected.difference(actual))==0
    included['geography_type']=included.GEOID.map(inventory.set_index('GEOID').water_only).map({True:'water-only',False:'land-containing'})
    included.to_csv(OUT/'county_all_199tracts_filings_2020jan_2026sep.csv',index=False)
    included[included.geography_type.eq('land-containing')].to_csv(OUT/'county_198landtracts_filings_2020jan_2026sep.csv',index=False)
    totals=included.groupby('GEOID').filings_2020.agg(total_filings='sum',months='size')
    inventory=inventory.merge(totals,on='GEOID',validate='one_to_one')
    old=acs_version(2021,crosswalk);new=acs_version(2024,crosswalk)
    inventory=inventory.merge(old[['GEOID','renter_households','renter_households_moe90']].rename(columns={'renter_households':'renters_2021','renter_households_moe90':'renters_moe90_2021'}),on='GEOID',how='left',validate='one_to_one')
    inventory=inventory.merge(new[['GEOID','renter_households']].rename(columns={'renter_households':'renters_2024'}),on='GEOID',how='left',validate='one_to_one')
    inventory['rate_eligible_fixed2021']=inventory.renters_2021.gt(0)&~inventory.water_only
    inventory['count_candidate']=~inventory.water_only
    inventory.to_csv(OUT/'county_tract_coverage_inventory.csv',index=False)
    regions=crosswalk.planning_region_code.value_counts().to_dict()
    summary={'legacy_county':'New Haven County FIPS09009, 2020 boundary',
        'official_tracts_including_water':len(inventory),'land_containing_tracts':len(land),
        'existing_city_tracts':len(city),'additional_land_tracts':len(land)-len(city),
        'filing_months':81,'filing_period':['2020-01','2026-09'],
        'land_tract_month_rows':int(included.geography_type.eq('land-containing').sum()),
        'missing_tract_months':len(expected.difference(actual)),
        'water_only_tracts':inventory.loc[inventory.water_only,['GEOID','total_filings']].to_dict(orient='records'),
        'zero_renter_land_tracts':inventory.loc[~inventory.water_only&inventory.renters_2021.eq(0),['GEOID','towns','renters_2021','renters_moe90_2021','renters_2024','total_filings']].to_dict(orient='records'),
        'fixed2021_rate_eligible_tracts':int(inventory.rate_eligible_fixed2021.sum()),
        'acs2021_eight_counts_complete_tracts':len(old),'acs2024_eight_counts_complete_tracts':len(new),
        'planning_region_distribution':regions,
        'official_county_recoding_crosscheck_tracts':len(official),
        'official_minor_boundary_parts':region_parts[region_parts.land_share.lt(.5)].to_dict(orient='records'),
        'cartographic_overlap_flags_below95pct':crosswalk.loc[crosswalk.cartographic_overlap_below_95pct,'GEOID'].tolist(),
        'partial_month_excluded':'2026-10, last_updated10/10/2026 in saved source',
        'labor_context_gap':None if (OUT/'waterbury_shelton_labor_acquisition.json').exists() else 'Waterbury-Shelton labor context pending',
        'labor_context_status':'See waterbury_shelton_labor_acquisition.json for acquired series, missing values and geographic continuity review.',
        'completeness_limit':'Complete source row grid establishes structural coverage; source reporting/geocoding completeness remains an assumption to review.'}
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2))
    sources=[ROOT/'data/raw/connecticut_monthly.csv',ROOT/'data/county_replication_audit/tl_2020_09_tract.zip',ROOT/'data/acs_refresh/acs22_cousub22_tract22_st09.txt']
    (OUT/'input_hashes.json').write_text(json.dumps([{'file':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()} for path in sources],indent=2))
    print(json.dumps(summary,indent=2),flush=True)


if __name__=='__main__':
    main()
