"""Complete the second metro's labor context for county replication."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import pandas as pd
from acquire_martian_inputs import get_bls, SECTORS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/county_replication_audit'


def main():
    series = [(name, 'SMU0947930' + code + '01') for name, code in SECTORS.items()]
    series.append(('metro_unemployment_rate', 'LAUMT094793000000003'))
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(get_bls, series))
    records = [record for result in results for record in result.get('rows', [])]
    if records:
        long = pd.DataFrame(records).sort_values(['feature','month'])
        assert not long.duplicated(['feature','month']).any()
        long.to_csv(OUT / 'waterbury_shelton_labor_monthly_long.csv', index=False)
        long.pivot(index='month',columns='feature',values='value').to_csv(OUT / 'waterbury_shelton_labor_monthly_wide.csv')
        long.groupby(['feature','series_id']).agg(first_month=('month','min'),last_month=('month','max'),numeric_observations=('value','count')).reset_index().to_csv(OUT/'waterbury_shelton_labor_coverage.csv',index=False)
    registry = pd.read_csv(OUT/'county_2020_to_2024_tract_mapping.csv',dtype={'GEOID':str,'GEOID_2024':str,'planning_region_code':str})
    registry['labor_area'] = registry.planning_region_code.map({'09170':'New Haven','09140':'Waterbury-Shelton'})
    registry['labor_area_code'] = registry.planning_region_code.map({'09170':'35300','09140':'47930'})
    assert registry.labor_area.notna().all()
    registry.to_csv(OUT/'county_tract_to_labor_area.csv',index=False)
    summary = {'area':'Waterbury-Shelton, CT',
        'series':[dict((key,value) for key,value in result.items() if key!='rows') for result in results],
        'series_acquired':sum(result['status']=='acquired' for result in results),
        'monthly_rows':len(records),
        'missing_values':[{'feature':record['feature'],'month':record['month']} for record in records if record['value'] is None],
        'assignment':'Latest planning-region/metro mapping. Historical definition continuity and release-date assumptions remain to review.'}
    (OUT/'waterbury_shelton_labor_acquisition.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2),flush=True)


if __name__=='__main__':
    main()
