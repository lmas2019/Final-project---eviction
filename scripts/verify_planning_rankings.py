"""Independent checks of planning ranking artifacts and immutable inputs."""
from pathlib import Path
import hashlib,json
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/planning_rankings'
checks=json.loads((OUT/'checks.json').read_text())
for name,expected in checks['input_sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected
s=pd.read_csv(OUT/'selected_tracts.csv',dtype={'GEOID':str})
summary=pd.read_csv(OUT/'strategy_summary.csv')
assert checks['monthly_rows']==544 and checks['monthly_material_events']==73
assert checks['three_month_rows']==416
groups=0
for h in [1,3]:
    a=pd.read_csv(OUT/f'comparison_values_{h}month.csv',dtype={'GEOID':str})
    assert not a.duplicated(['GEOID','target_month']).any()
    assert np.allclose(a.actual_rate*a.renter_households/1000,a.actual_count)
    assert np.allclose(a.regression_increase_count,a.regression_count-a.historical_count)
    event=(a.observed_increase_count>=2*h-1e-9)&(a.observed_increase_rate>=2*h-1e-9)
    assert (event==a.event).all()
    for (scenario,k,strategy,origin),g in s[s.horizon_months.eq(h)].groupby(['scenario','capacity','strategy','target_month']):
        pool=a[a.target_month.eq(origin)]
        if scenario=='exclude_uncertain':pool=pool[~pool.flag_high_denominator_uncertainty]
        score=strategy
        if strategy=='regression_positive_alerts':pool=pool[pool.regression_increase_rate>1e-9];score='regression_increase_rate'
        if strategy=='regression_material_alerts':pool=pool[pool.predicted_event];score='regression_increase_rate'
        expected=pool.sort_values([score,'GEOID'],ascending=[False,True]).head(k)
        assert set(g.GEOID)==set(expected.GEOID)
        groups+=1
    for _,row in summary[summary.horizon_months.eq(h)].iterrows():
        pool=a if row.scenario=='primary' else a[~a.flag_high_denominator_uncertainty]
        selected=s[(s.horizon_months==h)&(s.scenario==row.scenario)&(s.capacity==row.capacity)&(s.strategy==row.strategy)]
        assert len(selected)==row.selected_slots
        assert np.isclose(selected.actual_count.sum()/pool.actual_count.sum(),row.case_capture)
        assert np.isclose(selected.actual_event.sum()/pool.event.sum(),row.event_recall)
        assert selected.GEOID.nunique()==row.unique_tracts
print(f'PASS: {groups} nonempty ranked selections independently reconstructed; pooled burden/event metrics, units, source hashes and event definitions checked.')
