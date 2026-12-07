"""Independently reconcile the diagnostic selections to frozen forecasts."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/denominator_alert_review_v1'


def main():
    spec=json.loads((ROOT/'denominator_alert_review_v1_spec.json').read_text())
    pred=ROOT/'output/martian_step4_v1/all_predictions.csv'
    assert hashlib.sha256(pred.read_bytes()).hexdigest()==spec['frozen_predictions_sha256']
    frozen=pd.read_csv(pred,dtype={'GEOID':str})
    selections=pd.read_csv(OUT/'selected_top3_context.csv',dtype={'GEOID':str})
    keys=['sensitivity','paper_gap_months','model','origin','GEOID']
    joined=selections.merge(frozen[keys+['predicted','actual','reference_trailing3']],on=keys,
        validate='many_to_one',how='left',suffixes=('','_frozen'))
    for column in ['predicted','actual','reference_trailing3']:
        np.testing.assert_allclose(joined[column],joined[column+'_frozen'],rtol=1e-7,atol=1e-8)
    history=pd.read_csv(OUT/'renter_estimates_2021_2024.csv',dtype={'GEOID':str})
    history['public_release']=pd.to_datetime(history.public_release)
    joined=joined.merge(history[['GEOID','acs_year','renter_households','renter_households_moe90','public_release']],
        left_on=['GEOID','released_acs_year'],right_on=['GEOID','acs_year'],validate='many_to_one')
    np.testing.assert_array_equal(joined.released_renters,joined.renter_households)
    np.testing.assert_array_equal(joined.released_moe90,joined.renter_households_moe90)
    assert (joined.public_release<=pd.to_datetime(joined.origin+'-01')).all()
    assert (joined.loc[joined.origin<'2026-02','acs_year']==2023).all()
    for minimum in [1,2]:
        subset=joined[joined.rule==f'predicted_{minimum}case_rate2']
        assert (subset.expected_excess_cases>=minimum-1e-8).all()
        assert (subset.expected_excess_per1000_released>=2-1e-8).all()
    metrics=pd.read_csv(OUT/'origin_policy_metrics.csv')
    base=['sensitivity','paper_gap_months','model','origin']
    assert metrics.groupby(base).eligible_tracts.nunique().eq(1).all()
    for column in ['e1_r0_events','e1_r2_events','e2_r0_events','e2_r2_events','total_excess_cases']:
        assert metrics.groupby(base)[column].nunique().eq(1).all()
    assert (metrics.selected_count<=metrics.capacity).all()
    assert (metrics.loc[metrics.rule=='forced_k','selected_count']==metrics.loc[metrics.rule=='forced_k','capacity']).all()
    for column in ['excess_case_capture','excess_rate_capture','actual_rate_topk_overlap']:
        assert metrics[column].dropna().between(0,1+1e-10).all()
    # Recompute the report's primary released-rate event capture directly from selected source counts.
    chosen=joined[(joined.sensitivity=='full_11_labor')&(joined.paper_gap_months==3)&
        (joined.model=='MARTIAN')&(joined.view=='emerging')&(joined.policy=='released_rate')&(joined.rule=='forced_k')]
    matched=metrics[(metrics.sensitivity=='full_11_labor')&(metrics.paper_gap_months==3)&
        (metrics.model=='MARTIAN')&(metrics.view=='emerging')&(metrics.policy=='released_rate')&(metrics.rule=='forced_k')&(metrics.capacity==3)]
    for row in matched.itertuples():
        sample=chosen[chosen.origin==row.origin]
        excess=sample.actual_frozen-sample.reference_trailing3_frozen
        hits=int(((excess>=1)&(excess*1000/sample.renter_households>=2)).sum())
        assert hits==row.e1_r2_hits
        all_rows=frozen[(frozen.sensitivity=='full_11_labor')&(frozen.paper_gap_months==3)&(frozen.model=='MARTIAN')&(frozen.origin==row.origin)].copy()
        year=2023 if row.origin<'2026-02' else 2024
        released=history[history.acs_year==year].set_index('GEOID').renter_households
        old=history[history.acs_year==2021].set_index('GEOID').renter_households
        population=all_rows.GEOID.map(released)
        common=(population>0)&(all_rows.GEOID.map(old)>0)
        excess=all_rows.actual-all_rows.reference_trailing3
        total=int((common&(excess>=1)&(1000*excess/population>=2)).sum())
        assert total==row.e1_r2_events

    checks={'status':'passed','frozen_counts_reconciled':True,'published_exposures_reconciled':True,
        'no_future_release_used':True,'paired_cohort_and_event_totals_equal':True,
        'capacity_and_gates_checked':True,'capture_bounds_checked':True,
        'headline_event_hits_recomputed':True,'frozen_prediction_hash_unchanged':True,
        'selected_rows':len(selections),'origin_policy_rows':len(metrics)}
    (OUT/'independent_checks.json').write_text(json.dumps(checks,indent=2))
    print(json.dumps(checks,indent=2))


if __name__=='__main__':main()
