"""Freeze and verify only fully completed primary nowcast robustness groups.

No model fitting, threshold selection or changes to the live run. The subset is
determined by job completion and the original run order, never by performance.
"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib,json
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
RUN=ROOT/'output/martian_step5_v1';OUT=ROOT/'output/martian_step5_available_snapshot_v1'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def basic(frame):
 e=frame.predicted-frame.actual
 fold=frame.groupby('fold_id',sort=True).apply(lambda x:float(np.sqrt(np.mean((x.predicted-x.actual)**2))),include_groups=False)
 return {'rows':len(frame),'origins':frame.origin.nunique(),'mean_fold_rmse':float(fold.mean()),'pooled_rmse':float(np.sqrt(np.mean(e**2))),'mae':float(np.mean(abs(e)))}

def main():
 OUT.mkdir(parents=True,exist_ok=False)
 spec_path=ROOT/'martian_step5_v1_spec.json';spec=json.loads(spec_path.read_text())
 for item in spec['sources']:assert sha(ROOT/item['file'])==item['sha256'],item['file']
 jobs=json.loads((RUN/'planned_jobs.json').read_text());done={p.parent.name:json.loads(p.read_text()) for p in (RUN/'jobs').glob('*/complete.json')}
 # Include only this complete horizon/cohort, regardless of other partial fits.
 eligible=[j for j in jobs if j['sensitivity']=='full_11_labor' and j['gap']==1]
 assert len(eligible)==92 and all(j['job_id'] in done for j in eligible)
 frozen=pd.read_csv(ROOT/'output/martian_step4_v1/all_predictions.csv',dtype={'GEOID':str})
 original=frozen[(frozen.sensitivity=='full_11_labor')&(frozen.paper_gap_months==1)].copy()
 sides=pd.read_csv(RUN/'geographic_split.csv',dtype={'GEOID':str}).set_index('GEOID').side
 plans=pd.read_csv(ROOT/'output/martian_architecture_v1/walk_forward_fold_plan.csv')
 counts=pd.read_csv(ROOT/'output/county_replication_audit/county_198landtracts_filings_2020jan_2026sep.csv',dtype={'GEOID':str})
 counts['target_month']=counts.month.str[:7];actual=counts.set_index(['GEOID','target_month']).filings_2020
 records=[];job_hashes=[]
 # Preserve source jobs unchanged and verify every complete group before scoring.
 for job in eligible:
  folder=RUN/'jobs'/job['job_id'];metadata=done[job['job_id']];path=folder/'predictions.csv'
  assert metadata['protocol_sha256']==sha(spec_path) and metadata['predictions_sha256']==sha(path)
  frame=pd.read_csv(path,dtype={'GEOID':str});assert np.isfinite(frame.predicted).all()
  ref=original[(original.model=='MARTIAN')&(original.fold_id==job['fold'])]
  if job['experiment']=='spatial':ref=ref[ref.GEOID.map(sides).eq('heldout')]
  assert set(zip(frame.origin,frame.GEOID))==set(zip(ref.origin,ref.GEOID))
  expected=actual.reindex(pd.MultiIndex.from_frame(frame[['GEOID','target_month']])).to_numpy()
  np.testing.assert_array_equal(frame.actual,expected)
  plan=plans[(plans.sensitivity==job['sensitivity'])&(plans.paper_gap_months==job['gap'])&(plans.fold_id==job['fold'])].iloc[0]
  audit=json.loads((folder/'split_audit.json').read_text())
  assert audit['train']['latest_label']<=plan.fit_date and audit['validation']['latest_label']<=plan.fit_date
  assert set(audit['train']['origins']).isdisjoint(audit['validation']['origins'])
  if job['experiment']=='spatial':
   assert all(sides.loc[g]=='train' for k in ['train','validation'] for g in audit[k]['tracts'])
   assert all(sides.loc[g]=='heldout' for g in audit['test']['tracts'])
  else:
   assert audit['train']['rows']==plan.training_rows and audit['validation']['rows']==plan.validation_rows
  if 'epochs' in metadata:
   history=json.loads((folder/'history.json').read_text());assert metadata['best_epoch']==int(np.argmin(history['val_loss']))+1
   assert (frame.predicted>=frame.target_train_min-1e-5).all() and (frame.predicted<=frame.target_train_max+1e-5).all()
  if job['model']!='ridge':records.append(frame)
  job_hashes.append({'job_id':job['job_id'],'predictions_sha256':sha(path),'complete_sha256':sha(folder/'complete.json')})
 old=original[original.model=='MARTIAN'].copy();old['experiment']='repeat';records.append(old)
 # Baselines use the original matched primary cohort, with no refitting.
 historical=original[original.model.isin(['trailing6','hist_gradient_boosting','random_forest'])].copy();historical['experiment']='temporal_benchmark';records.append(historical)
 data=pd.concat(records,ignore_index=True)
 data.to_csv(OUT/'verified_predictions.csv',index=False)
 keys=['experiment','model','seed'];summary=[]
 for key,f in data.groupby(keys):summary.append(dict(zip(keys,key))|basic(f))
 summary=pd.DataFrame(summary);summary.to_csv(OUT/'per_seed_metrics.csv',index=False)
 stats=summary.groupby(['experiment','model']).agg(seeds=('seed','count'),rows_per_seed=('rows','first'),mean_fold_rmse_mean=('mean_fold_rmse','mean'),mean_fold_rmse_sd=('mean_fold_rmse','std'),pooled_rmse_mean=('pooled_rmse','mean'),mae_mean=('mae','mean'),mae_sd=('mae','std')).reset_index()
 stats.to_csv(OUT/'group_summary.csv',index=False)
 paired=[]
 for (model,seed),f in data[data.experiment=='ablation'].groupby(['model','seed']):
  full=data[(data.experiment=='repeat')&(data.model=='MARTIAN')&(data.seed==seed)]
  p=f.merge(full,on=['origin','GEOID'],suffixes=('_ablated','_full'),validate='one_to_one');assert len(p)==len(full)==len(f)
  np.testing.assert_array_equal(p.actual_ablated,p.actual_full)
  paired.append({'model':model,'seed':seed,'mean_fold_rmse_difference':basic(f)['mean_fold_rmse']-basic(full)['mean_fold_rmse'],'mae_difference':basic(f)['mae']-basic(full)['mae']})
 paired=pd.DataFrame(paired);paired.to_csv(OUT/'paired_branch_differences.csv',index=False)
 checks={'status':'passed','scope':'Completed primary gap1 nowcast groups only; all other horizons and employment-only repeats remain incomplete','source_outcomes_reconciled':True,'same_temporal_and_spatial_keys':True,'heldout_labels_excluded_from_fit_and_validation':True,'fit_label_dates_verified':True,'best_epoch_and_neural_bounds_verified':True,'original_frozen_inputs_unchanged':True,'no_new_fits':True,'no_model_selection_from_test_scores':True,'source_numeric_validation':'separate unresolved gate'}
 (OUT/'checks.json').write_text(json.dumps(checks,indent=2))
 manifest={'snapshot_time':datetime.now(ZoneInfo('America/New_York')).isoformat(),'completed_jobs_at_snapshot':len(done),'total_planned_jobs':len(jobs),'complete_primary_nowcast_jobs':len(eligible),'reported_horizon':'prior-month nowcast; NOT following-month prediction','selection':'all92planned primary-gap1 jobs complete; no selection by measured performance','protocol_sha256':sha(spec_path),'jobs':job_hashes,'original_prediction_sha256':sha(ROOT/'output/martian_step4_v1/all_predictions.csv'),'source_numeric_validation':'unresolved','run_is_not_complete':True}
 (OUT/'snapshot_manifest.json').write_text(json.dumps(manifest,indent=2))
 print('SNAPSHOT',len(done),'completed jobs;92complete primary-nowcast jobs verified')
 print(stats.to_string(index=False));print('\nPAIRED BRANCH DIFFERENCES (positive=worse after removal)');print(paired.groupby('model').agg(mean=('mean_fold_rmse_difference','mean'),sd=('mean_fold_rmse_difference','std'),mae_difference=('mae_difference','mean')).to_string())

if __name__=='__main__':main()
