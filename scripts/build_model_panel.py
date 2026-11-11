"""Build a geographically explicit, assumption-lagged candidate panel. No ML fit.

Checks prohibit future observation dates under panel_spec.json assumptions.
Historical revisions remain unresolved even when these checks pass.
"""
from pathlib import Path
import argparse
import hashlib
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXP = ROOT / 'output/expanded_indicators'
AUD = ROOT / 'output/data_access_audit'
parser = argparse.ArgumentParser()
parser.add_argument('--extra-lag-months',type=int,default=0,choices=[0,1])
args = parser.parse_args()
OUT = ROOT / ('output/model_panel_slower' if args.extra_lag_months else 'output/model_panel')
OUT.mkdir(parents=True, exist_ok=True)
spec = json.loads((ROOT / 'panel_spec.json').read_text())
if args.extra_lag_months:
    for key in ['filing_assumed_month_offset','bls_assumed_month_offset','zori_assumed_month_offset']:
        spec[key] += args.extra_lag_months
    spec['state_claims_assumed_delay_days'] += 7
    spec['version'] += '_slower_sensitivity'

def months(s):
    return pd.PeriodIndex(s, freq='M')

acs = pd.read_csv(EXP / 'new_haven_acs2021_candidate_features.csv', dtype={'GEOID':str}).set_index('GEOID')
assert acs.index.is_unique and (acs.renter_households > 0).all()
counts = pd.read_csv(AUD / 'new_haven_tract_month_counts.csv', dtype={'GEOID':str})
counts['period'] = months(counts.month)
assert not counts.duplicated(['GEOID','period']).any()
lookup = counts.set_index(['GEOID','period']).filings_2020
assert set(counts.GEOID) == set(acs.index)
periods = pd.period_range(spec['target_month_start'],spec['target_month_end'],freq='M')
bls = pd.read_csv(AUD / 'bls_candidate_city_unemployment.csv',dtype={'year':str})
bls['period_month'] = months(bls.year+'-'+bls.period.str[1:])
bls = bls.set_index('period_month').value_numeric
assert bls.index.is_unique
zori = pd.read_csv(EXP / 'new_haven_zillow_city_monthly.csv')
assert zori.RegionID.nunique() == 1
zori['period'] = months(zori.month)
zori = zori.set_index('period')
assert zori.index.is_unique
claims = {}
for kind in ['initial','continued']:
    f = pd.read_csv(EXP / f'connecticut_{kind}_claims_weekly.csv',parse_dates=['week_date'])
    assert not f.week_date.duplicated().any()
    claims[kind] = f.sort_values('week_date')

rows = []
monthly_provenance = []
for target in periods:
    origin = target.to_timestamp()
    assert origin >= pd.Timestamp(spec['acs_first_public_release'])
    fp = target - spec['filing_assumed_month_offset']
    bp = target - spec['bls_assumed_month_offset']
    zp = target - spec['zori_assumed_month_offset']
    # Every date is computed from the chosen forecast origin, not row position.
    f_available = (fp + spec['filing_assumed_month_offset']).to_timestamp()
    b_available = (bp + spec['bls_assumed_month_offset']).to_timestamp()
    z_available = (zp + spec['zori_assumed_month_offset']).to_timestamp()
    assert max(f_available,b_available,z_available) <= origin
    assert max(fp,bp,zp) < target
    shared = {'city_unemployment_pct': bls.get(bp,np.nan),
              'city_unemployment_change_3m_pp': bls.get(bp,np.nan)-bls.get(bp-3,np.nan),
              'city_zori': zori.zori.get(zp,np.nan),
              'city_zori_growth_3m': zori.growth_3months.get(zp,np.nan),
              'city_zori_growth_12m': zori.growth_12months.get(zp,np.nan)}
    provenance = {'target_month':str(target),'forecast_origin':str(origin.date()),
        'filing_latest_observation_month':str(fp),'filing_assumed_available_at':str(f_available.date()),
        'bls_observation_month':str(bp),'bls_assumed_available_at':str(b_available.date()),
        'zori_observation_month':str(zp),'zori_assumed_available_at':str(z_available.date()),
        'acs_available_at':spec['acs_first_public_release']}
    for kind, frame in claims.items():
        allowed = frame[frame.week_date + pd.Timedelta(days=spec['state_claims_assumed_delay_days']) <= origin]
        window = allowed.tail(4)
        assert len(window) == 4
        assert window.week_date.diff().dropna().eq(pd.Timedelta(days=7)).all()
        latest = window.week_date.max()
        assert latest < origin and (origin-latest).days <= 28
        shared[f'state_{kind}_claims_4wk_mean'] = window.claims.mean() if window.claims.notna().all() else np.nan
        provenance[f'{kind}_claims_last_week'] = str(latest.date())
        provenance[f'{kind}_claims_assumed_available_at'] = str((latest+pd.Timedelta(days=spec['state_claims_assumed_delay_days'])).date())
    monthly_provenance.append(provenance)
    for geoid, context in acs.iterrows():
        denom = context.renter_households
        row = {'GEOID':geoid,'target_month':str(target),'forecast_origin':str(origin.date()),
               'label_assumed_available_at':str((target+spec['filing_assumed_month_offset']).to_timestamp().date()),
               'target_filings':lookup.get((geoid,target),np.nan),
               'target_rate_per1000_2021_renters':1000*lookup.get((geoid,target),np.nan)/denom,
               'denominator_vintage':'2017-2021 ACS',
               **context.to_dict(), **shared}
        for offset in [0,1,2,3,4,5]:
            obs = fp-offset
            row[f'filing_history_{offset+1}'] = 1000*lookup.get((geoid,obs),np.nan)/denom
        row['filing_history_mean_3'] = np.mean([row[f'filing_history_{i}'] for i in range(1,4)])
        row['filing_history_mean_6'] = np.mean([row[f'filing_history_{i}'] for i in range(1,7)])
        row['filing_history_change_3'] = row['filing_history_1']-row['filing_history_4']
        row['seasonal_naive_rate'] = 1000*lookup.get((geoid,target-12),np.nan)/denom
        row['month_sin'] = np.sin(2*np.pi*target.month/12)
        row['month_cos'] = np.cos(2*np.pi*target.month/12)
        row['flag_high_denominator_uncertainty'] = context.renter_estimate_moe_fraction > .3
        rows.append(row)
panel = pd.DataFrame(rows)
assert len(panel) == len(acs)*len(periods)
assert not panel.duplicated(['GEOID','target_month']).any()
assert panel.target_filings.notna().all()
assert (panel.target_filings >= 0).all()
# The known same-month discrepancy is audit-only and excluded from predictors.
recon = pd.read_csv(AUD / 'tract_town_reconciliation.csv')
recon['target_month'] = pd.to_datetime(recon.month).dt.strftime('%Y-%m')
recon['diagnostic_tract_deficit_fraction'] = (recon.ctdata_town_filings-recon.ets_selected_tract_filings)/recon.ctdata_town_filings.where(recon.ctdata_town_filings>0)
recon[['target_month','diagnostic_tract_deficit_fraction']].to_csv(OUT / 'outcome_quality_diagnostics_NOT_predictors.csv',index=False)

history = ['filing_history_1','filing_history_mean_3','seasonal_naive_rate','month_sin','month_cos']
structural = spec['core_structural_candidates']
dynamic = ['city_unemployment_pct','city_unemployment_change_3m_pp','city_zori_growth_12m']
state = ['state_initial_claims_4wk_mean','state_continued_claims_4wk_mean']
groups = {'history':history, 'history_structural':history+structural,
          'history_structural_dynamic':history+structural+dynamic,
          'history_structural_dynamic_state':history+structural+dynamic+state}
missing = []
for name, features in groups.items():
    panel[f'eligible_{name}'] = panel[features].notna().all(axis=1)
    missing.append({'group':name,'features':len(features),'eligible_rows':int(panel[f'eligible_{name}'].sum()),
                    'ineligible_target_months':sorted(panel.loc[~panel[f'eligible_{name}'],'target_month'].unique())})
panel['eligible_common_comparison'] = panel['eligible_history_structural_dynamic_state']
panel.to_csv(OUT / 'candidate_tract_month_panel.csv',index=False)
pd.DataFrame(monthly_provenance).to_csv(OUT / 'monthly_input_timing.csv',index=False)
pd.DataFrame(missing).to_csv(OUT / 'feature_group_eligibility.csv',index=False)
pd.DataFrame({'feature':panel.columns,'missing_rows':panel.isna().sum().to_numpy()}).to_csv(OUT / 'missingness.csv',index=False)

inputs = [ROOT/'panel_spec.json', EXP/'new_haven_acs2021_candidate_features.csv',
          AUD/'new_haven_tract_month_counts.csv', AUD/'bls_candidate_city_unemployment.csv',
          EXP/'new_haven_zillow_city_monthly.csv',
          EXP/'connecticut_initial_claims_weekly.csv',EXP/'connecticut_continued_claims_weekly.csv']
manifest = {'specification':spec,'inputs':[{'file':str(p.relative_to(ROOT)), 'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in inputs],
            'features':groups,'prohibited_predictors':['target_filings','target_rate_per1000_2021_renters','label_assumed_available_at','target_month','GEOID','forecast_origin','diagnostic_tract_deficit_fraction'],
            'note':'GEOID and dates are join/validation keys, not numerically encoded predictors. Uncertainty flags support sensitivity analysis.'}
(OUT / 'panel_manifest.json').write_text(json.dumps(manifest,indent=2))
summary = {'tracts':len(acs),'target_months':len(periods),'rows':len(panel),
    'target_start':str(periods.min()),'target_end':str(periods.max()),
    'high_denominator_uncertainty_tracts':int(acs.renter_estimate_moe_fraction.gt(.3).sum()),
    'common_comparison_rows':int(panel.eligible_common_comparison.sum()),'groups':missing,
    'status':'Research candidate panel under unverified lag assumptions; no model fitted; not a historical as-of reconstruction'}
(OUT / 'panel_summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))

if __name__ == '__main__':
    pass
