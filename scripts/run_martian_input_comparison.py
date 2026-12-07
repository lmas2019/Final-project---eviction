"""Exploratory count forecasts using six-month histories and MARTIAN-style inputs."""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
EMPLOYMENT_ONLY = '--employment-only' in sys.argv
OUT = ROOT / 'output' / ('martian_employment_only_comparison_v1' if EMPLOYMENT_ONLY else 'martian_input_comparison_v1')
OUT.mkdir(parents=True, exist_ok=True)


def metrics(frame):
    error = frame.prediction - frame.actual
    rate_error = 1000 * error / frame.renter_households
    correlations = []
    for _, group in frame.groupby('target_month'):
        if group.prediction.nunique() > 1 and group.actual.nunique() > 1:
            correlations.append(group.prediction.corr(group.actual, method='spearman'))
    events = ((frame.actual - frame.reference >= 2) & (1000 * (frame.actual - frame.reference) / frame.renter_households >= 2))
    selected = frame.assign(increase_rate=1000 * (frame.prediction-frame.reference) / frame.renter_households).sort_values(['target_month','increase_rate','GEOID'], ascending=[True,False,True]).groupby('target_month').head(3)
    selected_events = ((selected.actual-selected.reference >= 2) & (1000*(selected.actual-selected.reference)/selected.renter_households >= 2))
    return {'rows': len(frame), 'origins': frame.target_month.nunique(),
        'RMSE_count': float(np.sqrt(np.mean(error**2))), 'MAE_count': float(np.abs(error).mean()),
        'MAE_rate_fixed2021': float(np.abs(rate_error).mean()),
        'mean_monthly_count_spearman': float(np.mean(correlations)),
        'material_events': int(events.sum()), 'top3_increase_events_captured': int(selected_events.sum()),
        'top3_increase_event_recall': float(selected_events.sum()/events.sum()) if events.sum() else None,
        'top3_increase_event_precision': float(selected_events.mean()),
        'raw_negative_predictions': int(frame.raw_prediction.lt(0).sum())}


def main():
    specification = {
        'version':'martian_input_comparison_v1', 'status':'Exploratory, previously inspected outcomes',
        'target':'one calendar target month filing count, issued at first day of that month',
        'filing_latest':'t-2 with six history months t-2 through t-7',
        'labor_latest':'t-3 with six history months t-3 through t-8; assumed lag, revised snapshots',
        'acs_policy':'2017-2021 before 2026-01-29; updated variants use 2020-2024 only at later forecast origins',
        'fixed_denominator':'2017-2021 renter estimate for all rate evaluation',
        'training_start':'2023-01', 'validation':['2024-07','2024-12'], 'evaluation':['2025-03','2026-09'],
        'training':'expanding monthly refits, only target labels with t+2 <= forecast origin',
        'preprocessing':'ridge training-only StandardScaler; no imputation; common eligible rows for all models',
        'settings':{'ridge_alpha':10,'random_forest':{'n_estimators':100,'max_depth':8,'min_samples_leaf':8,'random_state':1710},
            'hist_gradient_boosting':{'max_iter':100,'max_depth':3,'l2_regularization':10,'learning_rate':0.05,'early_stopping':False,'random_state':1710}},
        'selection':'validation count RMSE, model name tie-break; evaluation never selects the winner',
        'negative_rule':'retain raw values, clip at zero for primary metrics',
        'baselines':['latest_available','trailing_mean_3','trailing_mean_6','seasonal_naive'],
        'event':'at least 2 additional cases AND 2 per1000 fixed renters above available three-month mean; illustrative',
        'comparison_scope':'flat-sequence baselines before neural architecture; one forecast target month, not a three-month total',
        'new_211_inputs':'not included because ZIP/outcome geography and historical coverage require review',
        'employment_only_sensitivity': EMPLOYMENT_ONLY,
    }
    (OUT / 'experiment_spec.json').write_text(json.dumps(specification,indent=2))
    history_source = ROOT / 'output/data_access_audit/new_haven_tract_month_counts.csv'
    counts = pd.read_csv(history_source, dtype={'GEOID':str})
    counts['month'] = pd.PeriodIndex(pd.to_datetime(counts.month),freq='M')
    lookup = counts.set_index(['GEOID','month']).filings_2020
    old = pd.read_csv(ROOT/'output/martian_inputs/martian_eight_acs_counts_32tracts.csv',dtype={'GEOID':str}).set_index('GEOID')
    new = pd.read_csv(ROOT/'output/acs_refresh/martian_eight_acs_counts_2024_on_pilot_geoids.csv',dtype={'GEOID':str}).set_index('GEOID')
    acs_columns = [column for column in old.columns if column != 'acs_period']
    labor = pd.read_csv(ROOT/'output/martian_inputs/bls_metro_labor_monthly_wide.csv')
    labor['month'] = pd.PeriodIndex(labor.month,freq='M')
    labor = labor.set_index('month')
    if EMPLOYMENT_ONLY:
        labor = labor.drop(columns='metro_unemployment_rate')
    rows = []
    for target in pd.period_range('2023-01','2026-09',freq='M'):
        origin = target.to_timestamp()
        for geoid, context in old.iterrows():
            row = {'GEOID':geoid,'target_month':str(target),'origin':origin,
                'label_available':(target+2).to_timestamp(),'actual':lookup.get((geoid,target),np.nan),
                'renter_households':context.renter_households,
                'month_sin':np.sin(2*np.pi*target.month/12),'month_cos':np.cos(2*np.pi*target.month/12)}
            for lag in range(6):
                row[f'filing_{lag+1}'] = lookup.get((geoid,target-2-lag),np.nan)
                for name in labor.columns:
                    month = target-3-lag
                    row[f'labor_{name}_{lag+1}'] = labor.at[month,name] if month in labor.index else np.nan
            row['seasonal'] = lookup.get((geoid,target-12),np.nan)
            row['reference'] = np.mean([row[f'filing_{i}'] for i in range(1,4)])
            row['six_mean'] = np.mean([row[f'filing_{i}'] for i in range(1,7)])
            released = origin >= pd.Timestamp('2026-01-29')
            row['updated_acs_period'] = '2020-2024' if released else '2017-2021'
            for column in acs_columns:
                row['acs_old_'+column] = context[column]
                row['acs_updated_'+column] = new.at[geoid,column] if released else context[column]
            rows.append(row)
    panel = pd.DataFrame(rows)
    history = [f'filing_{i}' for i in range(1,7)] + ['seasonal','month_sin','month_cos']
    employment = [column for column in panel if column.startswith('labor_')]
    old_context = ['acs_old_'+column for column in acs_columns]
    updated_context = ['acs_updated_'+column for column in acs_columns]
    panel['eligible'] = panel[history+employment+old_context+updated_context+['actual']].notna().all(axis=1)
    panel.to_csv(OUT/'sequence_panel.csv',index=False)
    missing = panel.groupby('target_month').agg(eligible_rows=('eligible','sum'),tract_rows=('GEOID','size'))
    missing.to_csv(OUT/'sequence_coverage.csv')
    eligible = panel[panel.eligible].copy()
    models = {
        'latest_available':('baseline',[], 'filing_1'), 'trailing_mean_3':('baseline',[],'reference'),
        'trailing_mean_6':('baseline',[],'six_mean'), 'seasonal_naive':('baseline',[],'seasonal'),
        'ridge_history':('ridge',history,None),
        'ridge_history_acs2021':('ridge',history+old_context,None),
        'ridge_all_acs2021':('ridge',history+employment+old_context,None),
        'ridge_all_release_aware_acs':('ridge',history+employment+updated_context,None),
        'forest_all_acs2021':('forest',history+employment+old_context,None),
        'forest_all_release_aware_acs':('forest',history+employment+updated_context,None),
        'boosting_all_release_aware_acs':('boost',history+employment+updated_context,None),
    }
    predictions = []; audits = []
    for split, start, end in [('validation','2024-07','2024-12'),('evaluation','2025-03','2026-09')]:
        for month in sorted(eligible.loc[eligible.target_month.between(start,end),'target_month'].unique()):
            test = eligible[eligible.target_month.eq(month)]
            origin = test.origin.iloc[0]
            train = eligible[(eligible.label_available<=origin)&(eligible.origin<origin)]
            assert train.label_available.max()<=origin and len(train)>=32*12
            for name,(kind,columns,baseline) in models.items():
                if kind=='baseline':
                    raw = test[baseline].to_numpy()
                else:
                    if kind=='ridge': estimator = make_pipeline(StandardScaler(),Ridge(alpha=10))
                    elif kind=='forest': estimator = RandomForestRegressor(**specification['settings']['random_forest'],n_jobs=2)
                    else: estimator = HistGradientBoostingRegressor(**specification['settings']['hist_gradient_boosting'])
                    estimator.fit(train[columns],train.actual)
                    raw = estimator.predict(test[columns])
                assert np.isfinite(raw).all()
                frame=test[['GEOID','target_month','actual','renter_households','reference','updated_acs_period']].copy()
                frame['raw_prediction']=raw;frame['prediction']=np.maximum(raw,0)
                frame['model']=name;frame['split']=split;predictions.append(frame)
                audits.append({'model':name,'split':split,'origin':str(origin.date()),'training_rows':len(train),
                    'latest_label_available':str(train.label_available.max().date()),'features':len(columns)})
        print(f'Finished {split}',flush=True)
    predictions=pd.concat(predictions,ignore_index=True)
    results=pd.DataFrame([{'split':split,'model':name,**metrics(group)} for (split,name),group in predictions.groupby(['split','model'])])
    validation=results[results.split.eq('validation')].sort_values(['RMSE_count','model'])
    selection={'selected_model':validation.iloc[0].model,'basis':'validation RMSE_count only',
        'selected_learned':validation[~validation.model.isin(specification['baselines'])].iloc[0].model}
    (OUT/'validation_selection.json').write_text(json.dumps(selection,indent=2))
    predictions.to_csv(OUT/'predictions.csv',index=False);results.to_csv(OUT/'metrics.csv',index=False)
    pd.DataFrame(audits).to_csv(OUT/'training_availability_audit.csv',index=False)
    sources=[history_source,ROOT/'output/martian_inputs/martian_eight_acs_counts_32tracts.csv',ROOT/'output/acs_refresh/martian_eight_acs_counts_2024_on_pilot_geoids.csv',ROOT/'output/martian_inputs/bls_metro_labor_monthly_wide.csv']
    (OUT/'input_hashes.json').write_text(json.dumps([{'file':str(path.relative_to(ROOT)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()} for path in sources],indent=2))
    sensitivity=predictions[(predictions.split.eq('evaluation'))&(predictions.updated_acs_period.eq('2020-2024'))]
    pd.DataFrame([{'model':name,**metrics(group)} for name,group in sensitivity.groupby('model')]).to_csv(OUT/'acs_refresh_period_metrics.csv',index=False)
    april_september = predictions[(predictions.split.eq('evaluation')) & predictions.target_month.between('2026-04','2026-09')]
    pd.DataFrame([{'model':name,**metrics(group)} for name,group in april_september.groupby('model')]).to_csv(OUT/'april_september2026_metrics.csv',index=False)
    print(json.dumps(selection,indent=2));print(results[results.split.eq('evaluation')].sort_values('RMSE_count').to_string(index=False))


if __name__=='__main__':
    main()
