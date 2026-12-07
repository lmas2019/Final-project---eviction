from pathlib import Path
import json,hashlib
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parents[1];out=root/'output/martian_step5_available_snapshot_v1'
data=pd.read_csv(out/'verified_predictions.csv',dtype={'GEOID':str});summary=pd.read_csv(out/'per_seed_metrics.csv')
assert set(data.paper_gap_months)=={1} and set(data.sensitivity)=={'full_11_labor'}
for row in summary.itertuples():
 f=data[(data.experiment==row.experiment)&(data.model==row.model)&(data.seed==row.seed)]
 assert len(f)==row.rows and f.origin.nunique()==row.origins
 errors=(f.predicted-f.actual).to_numpy();fold_values=[]
 for fold in sorted(f.fold_id.unique()):
  ff=f[f.fold_id==fold];e=(ff.predicted-ff.actual).to_numpy();fold_values.append(float(np.linalg.norm(e)/np.sqrt(len(e))))
 np.testing.assert_allclose([sum(fold_values)/len(fold_values),np.linalg.norm(errors)/np.sqrt(len(errors)),np.abs(errors).sum()/len(errors)],[row.mean_fold_rmse,row.pooled_rmse,row.mae],atol=1e-12)
 assert not f.duplicated(['origin','GEOID']).any()
for seed in [1710,1711,1712]:
 full=data[(data.experiment=='repeat')&(data.seed==seed)]
 assert len(full)==1725
 for name in ['without_filing','without_labor','without_acs']:
  ablated=data[(data.experiment=='ablation')&(data.model==name)&(data.seed==seed)]
  assert set(zip(ablated.origin,ablated.GEOID))==set(zip(full.origin,full.GEOID))
spatial=data[data.experiment=='spatial'];assert set(spatial.groupby(['model','seed']).size())=={853}
ref=set(zip(spatial[spatial.model=='trailing6'].origin,spatial[spatial.model=='trailing6'].GEOID))
for _,f in spatial.groupby(['model','seed']):assert set(zip(f.origin,f.GEOID))==ref
groups=pd.read_csv(out/'group_summary.csv')
for row in groups.itertuples():
 f=summary[(summary.experiment==row.experiment)&(summary.model==row.model)]
 np.testing.assert_allclose(f.mean_fold_rmse.mean(),row.mean_fold_rmse_mean,atol=1e-12)
 if len(f)>1:np.testing.assert_allclose(f.mean_fold_rmse.std(ddof=1),row.mean_fold_rmse_sd,atol=1e-12)
manifest=json.loads((out/'snapshot_manifest.json').read_text())
for job in manifest['jobs']:
 p=root/'output/martian_step5_v1/jobs'/job['job_id']/'predictions.csv'
 assert hashlib.sha256(p.read_bytes()).hexdigest()==job['predictions_sha256']
report={'status':'passed','independent_metric_recalculation':True,'all_three_seeds_retained':True,'matched_ablation_keys':True,'matched_spatial_keys':True,'completed_job_hashes_unchanged':True,'scope':'Primary gap1 nowcast only; no completed next-month robustness claim'}
(out/'independent_checks.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
