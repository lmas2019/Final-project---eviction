"""Retrospective city-count pilot. Run from any directory; see README.md."""
from pathlib import Path
import os
ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR', str(ROOT / '.mplconfig'))
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error

OUT = ROOT / 'output'
OUT.mkdir(exist_ok=True)
daily = pd.read_csv(ROOT / 'data/raw/new_haven_daily_ctdata.csv')
daily['FileDate'] = pd.to_datetime(daily['FileDate'])
daily['nFilings'] = pd.to_numeric(daily['nFilings'], errors='raise')
assert not daily.duplicated(['geo', 'FileDate']).any(), 'Duplicate city-date records'
assert daily['geo'].eq('New Haven').all() and daily['geoType'].eq('t').all()
assert daily['nFilings'].ge(0).all() and daily['nFilings'].mod(1).eq(0).all()
# A month with no rows remains missing, not zero. Within observed months,
# totals sum supplied event-date aggregates; absent days are not imputed.
grouped = daily.groupby(daily['FileDate'].dt.to_period('M'))['nFilings'].sum()
months = pd.period_range(grouped.index.min(), '2026-09', freq='M')
series = grouped.reindex(months).astype(float)
monthly = series.rename('filings').to_frame()
monthly.index.name = 'month'
monthly.to_csv(OUT / 'new_haven_monthly.csv')

# Assume a one-full-month reporting lag: for target month t, the latest
# available complete month is t-2. Actual publication latency is unverified.
x = pd.DataFrame(index=months)
for lag in [2, 3, 4, 12]:
    x[f'lag_{lag}'] = series.shift(lag)
x['month_sin'] = np.sin(2 * np.pi * months.month / 12)
x['month_cos'] = np.cos(2 * np.pi * months.month / 12)
x['latest_available'] = series.shift(2)
x['trailing_three'] = series.shift(2).rolling(3, min_periods=3).mean()
x['seasonal_naive'] = series.shift(12)
x['actual'] = series
features = ['lag_2', 'lag_3', 'lag_4', 'lag_12', 'month_sin', 'month_cos']
eligible = x.dropna()
train = eligible.loc[:'2022-12']
validation = eligible.loc['2023-01':'2024-12']
test = eligible.loc['2025-01':'2026-09']
assert len(train) >= 24 and len(validation) >= 12 and len(test) >= 12
assert train.index.max() < validation.index.min() < test.index.min()
model = LinearRegression().fit(train[features], train['actual'])
# Fixed specification, no tuning or clipping. Evaluate once on final holdout.
tables, scores = [], []
for name, frame in [('validation', validation), ('test', test)]:
    result = frame[['actual', 'latest_available', 'trailing_three', 'seasonal_naive']].copy()
    result['linear_regression'] = model.predict(frame[features])
    result['split'] = name
    tables.append(result)
    for method in ['latest_available', 'trailing_three', 'seasonal_naive', 'linear_regression']:
        scores.append({'split': name, 'model': method, 'months': len(frame),
                       'MAE_filings': mean_absolute_error(result.actual, result[method]),
                       'RMSE_filings': np.sqrt(mean_squared_error(result.actual, result[method])),
                       'negative_predictions': int((result[method] < 0).sum())})
predictions = pd.concat(tables)
predictions.index.name = 'month'
predictions.to_csv(OUT / 'holdout_predictions.csv')
metrics = pd.DataFrame(scores)
metrics.to_csv(OUT / 'metrics.csv', index=False)
pd.Series(model.coef_, index=features, name='coefficient').to_csv(OUT / 'coefficients.csv')

# Per-year validation checks expose instability without fitting to holdout data.
rolling = []
for year in [2023, 2024]:
    history = eligible[eligible.index.year < year]
    window = eligible[eligible.index.year == year]
    m = LinearRegression().fit(history[features], history.actual)
    rolling.append({'year': year, 'months': len(window),
                    'linear_MAE': mean_absolute_error(window.actual, m.predict(window[features])),
                    'latest_available_MAE': mean_absolute_error(window.actual, window.latest_available)})
pd.DataFrame(rolling).to_csv(OUT / 'rolling_validation.csv', index=False)

raw = pd.read_csv(ROOT / 'data/raw/connecticut_monthly.csv', dtype={'GEOID': str})
audit = {
    'city_daily_rows': len(daily), 'first_city_date': str(daily.FileDate.min().date()),
    'last_city_date': str(daily.FileDate.max().date()),
    'excluded_partial_month': '2026-10',
    'months_without_city_rows': [str(p) for p in series[series.isna()].index],
    'city_duplicate_dates': int(daily.duplicated(['geo', 'FileDate']).sum()),
    'state_tract_month_rows': len(raw),
    'state_duplicate_geo_months': int(raw.duplicated(['GEOID', 'month']).sum()),
    'state_unlocated_filings': int(pd.to_numeric(raw.loc[raw.GEOID.eq('sealed'), 'filings_2020']).sum()),
    'state_unlocated_scope': 'All dates in downloaded state file; not assigned to New Haven',
    'train_months': len(train), 'validation_months': len(validation), 'test_months': len(test),
    'target': 'New Haven city monthly case filing count; NOT a rate or households',
    'reporting_lag': 'One full month assumed, unverified; revised retrospective data',
    'denominator_status': 'Census API returned Missing Key HTML; no valid denominator acquired',
    'boundary_status': 'CTData boundaries downloaded; vintages and compatibility unverified',
}
(OUT / 'audit.json').write_text(json.dumps(audit, indent=2))

fig, axes = plt.subplots(2, 1, figsize=(11, 8), constrained_layout=True)
axes[0].plot(months.to_timestamp(), series, color='#274c77', linewidth=1.5)
axes[0].axvspan(pd.Timestamp('2025-01-01'), pd.Timestamp('2026-10-01'), alpha=.12, color='orange', label='Final test period')
axes[0].set(title='New Haven monthly eviction filings: observed city aggregates', ylabel='Cases filed')
axes[0].legend()
held = predictions[predictions.split.eq('test')]
for col, label in [('actual', 'Observed'), ('linear_regression', 'Linear regression'), ('trailing_three', 'Three-month average')]:
    axes[1].plot(held.index.to_timestamp(), held[col], marker='.', label=label)
axes[1].set(title='Retrospective test: January 2025–September 2026', ylabel='Cases filed', xlabel='Target month')
axes[1].legend()
fig.savefig(OUT / 'pilot_results.png', dpi=150)
plt.close(fig)

report = '''# First pilot results

This is a retrospective New Haven **city-count** experiment, not yet the proposed tract-level filing-rate model. Source: CTData public daily town aggregates, retrieved November 2, 2026. October 2026 is excluded as partial. Months with no rows remain missing; source completeness within observed months is not independently established.

## Experiment

Train through December 2022; validate January 2023–December 2024; final test January 2025–September 2026. Features are filing counts 2, 3, 4, and 12 months before the target plus sine/cosine seasonality. A one-full-month reporting lag is assumed: a forecast for month t uses filings no later than t-2. Actual reporting latency must be verified. No tuning or clipping is applied. Pre-pandemic averages supplied by Eviction Lab are not treated as historical monthly observations.

## Errors on identical months

''' + metrics.round(2).to_string(index=False) + '''

MAE is average absolute error in filing cases per month; smaller is better. These results do not establish prevention impact or neighborhood-level usefulness. Negative predictions, if any, are counted in the table.

## Limitations and next work

- Current revised data are used; historical release vintages were not available. This is not a real-time backtest.
- Pandemic-era policy changes can distort training. Inspect rolling_validation.csv and test a separately declared post-policy experiment before further holdout use.
- No renter denominator, geographic crosswalk validation, independent source reconciliation, or reporting-completeness confirmation is complete.
- Sparse event-date rows do not by themselves prove that unlisted dates have zero cases.
- No future operational forecast is issued. The held-out predictions are historical comparisons.
- Verify source terms before redistributing data; retain source attribution in any report.
- Next, establish tract membership/vintage and renter-household estimates, then revisit the chosen rate target. Do not tune repeatedly on this now-inspected test period.
'''
(OUT / 'PILOT_RESULTS.md').write_text(report, encoding='utf-8')
print(metrics.round(2).to_string(index=False))
print(json.dumps(audit, indent=2))
