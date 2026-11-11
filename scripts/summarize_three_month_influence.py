"""Describe window influence; do not select models or alter forecasts."""
from pathlib import Path
import json
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/three_month_experiment'
s=json.loads((OUT/'selection.json').read_text())
b=s['selected_baseline'];m=s['selected_learned']
d=pd.read_csv(OUT/'errors_by_origin.csv')
w=d[d.model.isin([b,m])].pivot(index='target_month',columns='model',values='MAE_total_rate')
w['regression_minus_baseline']=w[m]-w[b]
w['mean_difference_without_this_origin']=[w.drop(index=origin).regression_minus_baseline.mean() for origin in w.index]
w.to_csv(OUT/'origin_influence.csv')
g=pd.read_csv(OUT/'errors_by_tract.csv',dtype={'GEOID':str})
v=g[g.model.isin([b,m])].pivot(index='GEOID',columns='model',values='MAE_total_rate')
v['regression_minus_baseline']=v[m]-v[b]
v.to_csv(OUT/'tract_model_comparison.csv')
info={'origins_regression_better':int(w.regression_minus_baseline.lt(0).sum()),'origins':len(w),
      'tracts_regression_better':int(v.regression_minus_baseline.lt(0).sum()),'tracts':len(v),
      'range_leave_one_origin_out_mean_rate_error_difference':[float(w.mean_difference_without_this_origin.min()),float(w.mean_difference_without_this_origin.max())],
      'latest_origin_difference':float(w.loc['2026-07','regression_minus_baseline']),
      'mean_difference_excluding_latest_origin':float(w.loc['2026-07','mean_difference_without_this_origin']),
      'note':'Descriptive influence in overlapping data; no threshold/model tuning or independence/significance claim'}
(OUT/'influence_summary.json').write_text(json.dumps(info,indent=2))
print(json.dumps(info,indent=2))
