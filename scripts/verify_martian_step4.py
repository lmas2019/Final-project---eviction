"""Independent checks of saved walk-forward experiment keys and outcomes."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'output/martian_step4_v1'


def main():
    checks = json.loads((OUT/'evaluation_checks.json').read_text())
    assert checks['all_planned_nonempty_jobs_complete']
    manifest=json.loads((OUT/'run_manifest.json').read_text())
    for file,key in [('scripts/evaluate_martian_step4.py','runner_sha256'),('scripts/martian_network.py','network_sha256'),('martian_architecture_v1_spec.json','spec_sha256')]:
        actual_hash=hashlib.sha256((ROOT/file).read_bytes()).hexdigest()
        if key=='runner_sha256' and actual_hash!=manifest[key]:
            fix=json.loads((OUT/'reporting_fix_provenance.json').read_text())
            assert actual_hash==fix['patched_runner_sha256']
            assert manifest[key]==fix['training_runner_sha256']
            assert hashlib.sha256((OUT/'evaluation_runner_at_training.py').read_bytes()).hexdigest()==manifest[key]
            assert fix['training_and_predictions_unchanged']
        else:
            assert actual_hash==manifest[key]

    assert checks['completed_jobs'] == checks['expected_jobs'] == 270
    data = pd.read_csv(OUT/'all_predictions.csv', dtype={'GEOID':str})
    assert len(data) == 137610
    assert np.isfinite(data[['actual','predicted']].to_numpy()).all()
    assert set(data.seed) == {1710}
    assert not data.duplicated(['sensitivity','paper_gap_months','model','origin','GEOID']).any()
    source = pd.read_csv(ROOT/'output/county_replication_audit/county_198landtracts_filings_2020jan_2026sep.csv', dtype={'GEOID':str})
    source['target_month'] = pd.to_datetime(source.month).dt.strftime('%Y-%m')
    joined = data.merge(source[['GEOID','target_month','filings_2020']],
        on=['GEOID','target_month'],validate='many_to_one',how='left')
    np.testing.assert_array_equal(joined.actual,joined.filings_2020)
    assert data.groupby(['sensitivity','paper_gap_months','origin','GEOID']).model.nunique().eq(10).all()
    for sensitivity, expected in [('full_11_labor',1725),('employment_only_10',2862)]:
        subset=data[data.sensitivity==sensitivity]
        assert subset.groupby(['paper_gap_months','model']).size().eq(expected).all()
    full=data[data.sensitivity=='full_11_labor']
    assert not full.origin.isin(['2026-01','2026-02','2026-03','2026-04','2026-05','2026-06']).any()
    for row in data[['origin','paper_gap_months','target_month','latest_filing_month','latest_labor_month']].drop_duplicates().itertuples():
        origin=pd.Period(row.origin,freq='M')
        assert pd.Period(row.target_month,freq='M')==origin-2+row.paper_gap_months
        assert pd.Period(row.latest_filing_month,freq='M')==origin-2
        assert pd.Period(row.latest_labor_month,freq='M')==origin-3
    folds=pd.read_csv(OUT/'planned_folds.csv')
    assert (pd.to_datetime(folds.latest_validation_label_available)<=pd.to_datetime(folds.fit_date)).all()
    availability=pd.read_csv(ROOT/'output/martian_architecture_v1/sample_availability.csv',dtype={'GEOID':str})
    training_vintages=set()
    for row in folds.itertuples():
        eligible=availability[(availability.sensitivity==row.sensitivity)&(availability.paper_gap_months==row.paper_gap_months)&availability.inputs_complete&availability.outcome_present]
        train=eligible[(eligible.origin<row.fold_id)&(~eligible.origin.isin(row.validation_origins.split(',')))&(pd.to_datetime(eligible.label_assumed_available_at)<=pd.Timestamp(row.fit_date))]
        training_vintages.update(train.acs_period.unique())
    assert training_vintages=={'2017-2021'}

    neural=data[data.model.isin(['MARTIAN','single_LSTM','flat_MLP'])]
    assert (neural.predicted>=neural.target_train_min-1e-5).all()
    assert (neural.predicted<=neural.target_train_max+1e-5).all()
    metrics=pd.read_csv(OUT/'summary_metrics.csv')
    for row in metrics.itertuples():
        frame=data[(data.sensitivity==row.sensitivity)&(data.paper_gap_months==row.paper_gap_months)&(data.model==row.model)]
        np.testing.assert_allclose(np.sqrt(np.mean((frame.predicted-frame.actual)**2)),row.rmse,rtol=1e-7)
    spec=json.loads((ROOT/'martian_architecture_v1_spec.json').read_text())
    for item in spec['sources']:
        assert hashlib.sha256((ROOT/item['file']).read_bytes()).hexdigest()==item['sha256']
    report={'status':'passed','jobs':270,'prediction_rows':len(data),
        'exact_observed_outcomes_verified':True,'same_model_keys':True,
        'timing_and_missingness_verified':True,'neural_bounds_verified':True,
        'all_training_uses_older_ACS_vintage':True,'saved_metrics_recomputed':True,'locked_source_hashes_verified':True,
        'scope':'Single seed only; no claim of completed step5 or causal validation'}
    (OUT/'independent_verification.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))


if __name__=='__main__':
    main()
