"""Audit user-entered 211 counts without relying on stale template formulas."""
from datetime import datetime, timedelta
from pathlib import Path
import hashlib
import json
import xml.etree.ElementTree as ET
import zipfile
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/211_manual_analysis'
OUT.mkdir(parents=True, exist_ok=True)
NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
CATEGORIES = {
    'Housing & Shelter': 'housing_shelter', 'Food': 'food', 'Utilities': 'utilities',
    'Healthcare & COVID-19': 'healthcare', 'Mental Health & Addictions': 'mental_health',
    'Employment & Income': 'employment_income', 'Clothing & Household': 'clothing_household',
    'Child Care & Parenting': 'childcare_parenting', 'Government & Legal': 'government_legal',
    'Transportation Assistance': 'transportation', 'Education': 'education', 'Disaster': 'disaster', 'Other': 'other',
}


def main():
    paths = sorted((ROOT / 'data/211_manual').glob('211_user_entry_*.xlsx'))
    assert len(paths) == 1, 'Choose a source explicitly if additional workbook versions arrive'
    path = paths[0]
    records = []
    with zipfile.ZipFile(path) as archive:
        strings = []
        if 'xl/sharedStrings.xml' in archive.namelist():
            strings = [''.join(item.itertext()) for item in ET.fromstring(archive.read('xl/sharedStrings.xml')).findall('m:si', NS)]
        document = ET.fromstring(archive.read('xl/worksheets/sheet2.xml'))
        headers = {}
        for row in document.findall('.//m:sheetData/m:row', NS):
            values = {}
            for cell in row.findall('m:c', NS):
                column = ''.join(character for character in cell.attrib['r'] if character.isalpha())
                element = cell.find('m:v', NS)
                value = element.text if element is not None else None
                if cell.attrib.get('t') == 's' and value is not None:
                    value = strings[int(value)]
                if cell.attrib.get('t') == 'inlineStr':
                    value = ''.join(cell.find('m:is', NS).itertext())
                values[column] = value
            if row.attrib['r'] == '7':
                headers = values
                assert set(CATEGORIES).issubset(set(headers.values()))
                continue
            zipcode = values.get('A')
            if not zipcode or not zipcode.isdigit():
                continue
            zipcode = zipcode.zfill(5)
            if not values.get('B'):
                continue
            start = datetime(1899, 12, 30) + timedelta(days=float(values['B']))
            end = datetime(1899, 12, 30) + timedelta(days=float(values['C']))
            assert start.day == 1 and end.date() == (pd.Timestamp(start) + pd.offsets.MonthEnd(0)).date()
            record = {'ZIP': zipcode, 'month': start.strftime('%Y-%m'), 'period_start': start.date().isoformat(),
                'period_end': end.date().isoformat(), 'source_excel_row': int(row.attrib['r'])}
            for column, label in headers.items():
                if label in CATEGORIES:
                    raw = values.get(column)
                    value = None if raw in [None, ''] else float(raw)
                    if value is not None:
                        assert value >= 0 and value.is_integer(), f'Invalid count at {column}{row.attrib["r"]}'
                        value = int(value)
                    record[CATEGORIES[label]] = value
            records.append(record)
    data = pd.DataFrame(records)
    assert not data.duplicated(['ZIP', 'month']).any()
    assert set(data.month) == set(pd.period_range('2026-04', '2026-09', freq='M').astype(str))
    counts = list(CATEGORIES.values())
    raw_complete = int(data[counts].notna().all(axis=1).sum())
    raw_any = int(data[counts].notna().any(axis=1).sum())
    data.to_csv(OUT / 'original_user_entry_values.csv', index=False)
    data['additional_pdf_source'] = ''
    recovered_rows = 0
    for source in sorted((ROOT / 'output/211_collector/parsed').glob('for_zip_codes_06716_2026-*_count_*.json')):
        report = json.loads(source.read_text())
        month = report['period_start'][:7]
        match = data.index[data.ZIP.eq('06716') & data.month.eq(month)]
        if len(match) != 1:
            continue
        index = match[0]
        changed = False
        assert report['geography_label'] == 'FOR ZIP CODES: 06716' and report['display_mode'] == 'count'
        for item in report['records']:
            if item['level'] == 'category' and item['category'] in CATEGORIES:
                column = CATEGORIES[item['category']]
                if pd.isna(data.at[index, column]):
                    data.at[index, column] = item['value']
                    changed = True
                else:
                    assert data.at[index, column] == item['value'], f'Workbook/PDF conflict for {month} {column}'
        if changed:
            recovered_rows += 1
            data.at[index,'additional_pdf_source'] = str(source.relative_to(ROOT))
    data['entered_categories'] = data[counts].notna().sum(axis=1)
    data['computed_category_total'] = data[counts].sum(axis=1, min_count=13)
    denominators = pd.read_csv(ROOT / 'output/zip_denominators/acs2024_zcta_denominators_national.csv', dtype={'ZCTA': str})
    data = data.merge(denominators, left_on='ZIP', right_on='ZCTA', how='left', validate='many_to_one')
    data['housing_requests_per1000_residents'] = 1000 * data.housing_shelter / data.population.where(data.population > 0)
    data['housing_requests_per1000_renter_households'] = 1000 * data.housing_shelter / data.renter_households.where(data.renter_households > 0)
    data['zip_zcta_match_status'] = data.ZCTA.notna().map({True: 'same code, geographic correspondence pending', False: 'no matching ZCTA'})
    data.to_csv(OUT / 'zip_month_counts_with_denominators.csv', index=False)
    expected = pd.MultiIndex.from_product([sorted(data.ZIP.unique()), pd.period_range('2026-04', '2026-09', freq='M').astype(str)], names=['ZIP','month'])
    full = data.set_index(['ZIP','month']).reindex(expected)
    missing = full[full[counts].isna().any(axis=1)].copy()
    missing['missing_categories'] = missing[counts].apply(lambda row: ', '.join(row.index[row.isna()]), axis=1)
    missing[['source_excel_row','entered_categories','missing_categories']].to_csv(OUT / 'incomplete_zip_months.csv')
    common = data.groupby('ZIP').housing_shelter.count()
    fixed_zips = common[common.eq(6)].index
    fixed = data[data.ZIP.isin(fixed_zips)]
    monthly = fixed.groupby('month').agg(ZIPs=('ZIP','nunique'), housing_requests=('housing_shelter','sum'), food_requests=('food','sum'), utilities_requests=('utilities','sum'))
    monthly.to_csv(OUT / 'fixed_coverage_monthly_counts.csv')
    trends = fixed.pivot(index='ZIP', columns='month', values='housing_shelter')
    trends['april_to_september_change'] = trends['2026-09'] - trends['2026-04']
    trends.to_csv(OUT / 'housing_six_month_trajectories.csv')
    summary = {'source': str(path.relative_to(ROOT)), 'source_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'rows_with_ZIP_and_dates': len(data), 'ZIPs': int(data.ZIP.nunique()),
        'original_user_rows_with_any_count': raw_any, 'original_user_rows_with_all_13_counts': raw_complete,
        'rows_recovered_from_previously_verified_PDFs': recovered_rows,
        'rows_with_any_count': int(data.entered_categories.gt(0).sum()),
        'rows_with_all_13_counts': int(data.entered_categories.eq(13).sum()),
        'missing_category_cells': int(full[counts].isna().sum().sum()),
        'duplicate_keys': 0, 'noninteger_or_negative_counts': 0,
        'unmatched_ZCTA_codes': sorted(data.loc[data.ZCTA.isna(),'ZIP'].unique()),
        'fixed_housing_coverage_ZIPs': len(fixed_zips),
        'fixed_monthly_housing': monthly.housing_requests.to_dict(),
        'missing_ZIP_reason': 'unknown; no suppression policy inferred',
        'limits': ['User transcription has not been checked against all PDFs.', 'Only top categories entered; no separate rent-assistance count.',
            'Computed category total has no independent printed-total reconciliation.', 'ZIP/ZCTA correspondence requires geographic review.',
            'Six months supports descriptive analysis; predictive evaluation requires aligned outcomes and more temporal evidence.']}
    (OUT / 'audit_summary.json').write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
