"""Independently reconcile the completed step5 files without neural training."""
from pathlib import Path
import hashlib,json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/martian_step5_v1'

def main():
    spec_path=ROOT/'martian_step5_v1_spec.json';spec=json.loads(spec_path.read_text())
    for item in spec['sources']:assert hashlib.sha256((ROOT/item['file']).read_bytes()).hexdigest()==item['sha256'],item['file']
    jobs=json.loads((OUT/'planned_jobs.json').read_text());assert len(jobs)==spec['jobs']
    sides=pd.read_csv(OUT/'geographic_split.csv',dtype={'GEOID':str}).set_index('GEOID').side
    assert sides.value_counts().to_dict()=={'train':99,'heldout':99} or sides.value_counts().to_dict()=={'heldout':99,'train':99}
    plans=pd.read_csv(ROOT/'output/martian_architecture_v1/walk_forward_fold_plan.csv')
    source=pd.read_csv(ROOT/'output/county_replication_audit/county_198landtracts_filings_2020jan_2026sep.csv',dtype={'GEOID':str})
    source['target_month']=source.month.str[:7];observed=source.set_index(['GEOID','target_month']).filings_2020
    original=pd.read_csv(ROOT/'output/martian_step4_v1/all_predictions.csv',dtype={'GEOID':str})
    data=pd.read_csv(OUT/'all_predictions.csv',dtype={'GEOID':str})
    for job in jobs:
        folder=OUT/'jobs'/job['job_id'];done=json.loads((folder/'complete.json').read_text())
        assert done['protocol_sha256']==hashlib.sha256(spec_path.read_bytes()).hexdigest()
        assert done['predictions_sha256']==hashlib.sha256((folder/'predictions.csv').read_bytes()).hexdigest()
        frame=pd.read_csv(folder/'predictions.csv',dtype={'GEOID':str})
        assert len(frame)==done['rows'] and np.isfinite(frame.predicted).all()
        plan=plans[(plans.fold_id==job['fold'])&(plans.paper_gap_months==job['gap'])&(plans.sensitivity==job['sensitivity'])].iloc[0]
        reference=original[(original.sensitivity==job['sensitivity'])&(original.paper_gap_months==job['gap'])&(original.fold_id==job['fold'])&(original.model=='MARTIAN')]
        if job['experiment']=='spatial':reference=reference[reference.GEOID.map(sides)=='heldout']
        assert set(zip(frame.origin,frame.GEOID))==set(zip(reference.origin,reference.GEOID))
        expected=observed.reindex(pd.MultiIndex.from_frame(frame[['GEOID','target_month']])).to_numpy()
        np.testing.assert_array_equal(frame.actual,expected)
        gap=frame.paper_gap_months.astype(int)
        origin=pd.PeriodIndex(frame.origin,freq='M');target=pd.PeriodIndex(frame.target_month,freq='M')
        assert all(target[i]==origin[i]-2+gap.iloc[i] for i in range(len(frame)))
        assert (pd.PeriodIndex(frame.latest_filing_month,freq='M')==origin-2).all()
        assert (pd.PeriodIndex(frame.latest_labor_month,freq='M')==origin-3).all()
        audit=json.loads((folder/'split_audit.json').read_text())
        assert set(audit['train']['origins']).isdisjoint(audit['validation']['origins'])
        assert audit['train']['latest_label']<=plan.fit_date and audit['validation']['latest_label']<=plan.fit_date
        if job['experiment']=='spatial':
            for split in ['train','validation']:assert all(sides.loc[t]=='train' for t in audit[split]['tracts'])
            assert all(sides.loc[t]=='heldout' for t in audit['test']['tracts'])
        else:
            assert audit['train']['rows']==plan.training_rows and audit['validation']['rows']==plan.validation_rows
        if 'epochs' in done:
            assert 1<=done['epochs']<=200 and 1<=done['best_epoch']<=done['epochs']
            assert (frame.predicted>=frame.target_train_min-1e-5).all() and (frame.predicted<=frame.target_train_max+1e-5).all()
            history=json.loads((folder/'history.json').read_text())
            assert done['best_epoch']==int(np.argmin(history['val_loss']))+1
    metrics=pd.read_csv(OUT/'per_seed_metrics.csv')
    group=['experiment','sensitivity','paper_gap_months','model','seed']
    assert not data.duplicated(group+['origin','GEOID']).any()
    for row in metrics.itertuples():
        f=data
        for col in group:f=f[f[col]==getattr(row,col)]
        error=f.predicted-f.actual
        np.testing.assert_allclose([np.sqrt(np.mean(error**2)),np.mean(abs(error))],[row.rmse,row.mae],rtol=1e-7)
        fold_rmse=f.groupby('fold_id').apply(lambda g:np.sqrt(np.mean((g.predicted-g.actual)**2)),include_groups=False).mean()
        np.testing.assert_allclose(fold_rmse,row.mean_fold_rmse,rtol=1e-7)
    original_m=original[original.model=='MARTIAN'].sort_values(['sensitivity','paper_gap_months','origin','GEOID'])
    reused=data[(data.experiment=='repeat')&(data.seed==1710)].sort_values(['sensitivity','paper_gap_months','origin','GEOID'])
    np.testing.assert_allclose(original_m.predicted,reused.predicted,atol=1e-12,rtol=1e-12)
    fixes=json.loads((OUT/'fixed2021_checks.json').read_text());assert len(fixes)==36 and all(r['train_and_validation_unchanged'] for r in fixes)
    result={'status':'passed','jobs':len(jobs),'new_neural_fits':spec['new_neural_fits'],'observed_counts_reconciled':True,'primary_and_spatial_keys_verified':True,'heldout_labels_excluded_from_fit_and_validation':True,'chronology_checked':True,'all_seed_results_retained':True,'saved_errors_independently_recomputed':True,'original_seed_predictions_preserved':True,'source_hashes_unchanged':True,'fixed2021_checkpoint_reuse_gate_passed':True,'source_numeric_validation':'separate unresolved gate unless an official subject-table export is acquired','scope':'Computational robustness checks, not exact Dallas reproduction or prospective effectiveness evidence'}
    (OUT/'independent_verification.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))

if __name__=='__main__':main()
