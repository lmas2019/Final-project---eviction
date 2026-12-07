"""Post-evaluation context audit; never changes the locked rankings or fits."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/martian_step4_v1'


def main():
    data=pd.read_csv(OUT/'all_predictions.csv',dtype={'GEOID':str})
    for year in [2021,2024]:
        census=pd.read_csv(ROOT/f'output/county_replication_audit/county_198tracts_eight_acs_counts_{year}.csv',dtype={'GEOID':str})
        census=census[['GEOID','renter_households','renter_households_moe90']].rename(columns={
            'renter_households':f'renters_acs{year}',
            'renter_households_moe90':f'renters_moe90_acs{year}'})
        data=data.merge(census,on='GEOID',validate='many_to_one')
    data=data[data.renter_households>0].copy()
    np.testing.assert_array_equal(data.renter_households,data.renters_acs2021)
    data['predicted_rate']=1000*data.predicted/data.renter_households
    data['predicted_increase']=data.predicted-data.reference_trailing3
    data['predicted_increase_rate']=1000*data.predicted_increase/data.renter_households
    data['actual_increase']=data.actual-data.reference_trailing3
    data['actual_qualifying_event']=(data.actual_increase>=2)&(1000*data.actual_increase/data.renter_households>=2)
    data['old_denominator_moe_exceeds_estimate']=data.renters_moe90_acs2021>data.renters_acs2021
    data['old_denominator_below100_descriptive_flag']=data.renters_acs2021<100
    data['predicted_below_one_case']=data.predicted<1
    # Context only: these newer estimates do not rerank the locked primary lists.
    newer=data.origin>='2026-02'
    data['held_release_renters']=np.where(newer,data.renters_acs2024,data.renters_acs2021)
    data['held_release_renters_moe90']=np.where(newer,data.renters_moe90_acs2024,data.renters_moe90_acs2021)
    data['held_release_period']=np.where(newer,'2020-2024','2017-2021')
    grouping=['sensitivity','paper_gap_months','model','origin']
    selections=[]
    summaries=[]
    for view,column in [('level','predicted_rate'),('emerging','predicted_increase_rate')]:
        selected=data.sort_values(grouping+[column,'GEOID'],ascending=[True]*len(grouping)+[False,True]).groupby(grouping,sort=False).head(3).copy()
        selected['view']=view
        selected['rank']=selected.groupby(grouping).cumcount()+1
        assert selected.groupby(grouping).size().eq(3).all()
        selections.append(selected)
        for keys,frame in selected.groupby(grouping[:3]):
            summaries.append(dict(zip(grouping[:3],keys))|{'view':view,'selected_rows':len(frame),
                'share_denominator_below100':float(frame.old_denominator_below100_descriptive_flag.mean()),
                'share_denominator_moe_exceeds_estimate':float(frame.old_denominator_moe_exceeds_estimate.mean()),
                'share_prediction_below_one_case':float(frame.predicted_below_one_case.mean()),
                'median_renter_denominator':float(frame.renter_households.median()),
                'share_selected_with_qualifying_actual_increase':float(frame.actual_qualifying_event.mean())})
    selected=pd.concat(selections,ignore_index=True)
    assert len(selected)==4320
    assert not selected.duplicated(grouping+['view','GEOID']).any()
    selected.to_csv(OUT/'selected_top3_with_denominator_context.csv',index=False)
    pd.DataFrame(summaries).to_csv(OUT/'shortlist_reliability_summary.csv',index=False)
    (OUT/'shortlist_audit_notes.json').write_text(json.dumps({
        'purpose':'Post-hoc reliability context, not a change to the registered evaluation',
        'rankings_changed':False,'models_refit':False,
        'held_release_context':'Latest within the two archived 2021/2024 vintages only; intermediate ACS releases are not reconstructed.',
        'below100':'Descriptive flag only, not a validated exclusion rule',
        'event_threshold':'Two-case requirement can exclude a one-case increase in a very small area',
        'exposure_example':{'GEOID':'09009180602','acs2021_renters':8,'acs2021_moe90':16,
            'acs2024_renters':122,'acs2024_moe90':76,
            'May2025_gap1_MARTIAN_prediction':0.6591489,'observed_target_filings':1,
            'interpretation':'Older noisy denominator magnifies the rate; later estimate was not yet released at May2025 issuance.'},
        'next_step':'Review exposure uncertainty, intervening ACS vintages, thresholds and abstention with project goals before revising alert rules.'},indent=2))
    print('Saved fixed-ranking reliability audit:',len(selected),'selected rows.')


if __name__=='__main__':
    main()
