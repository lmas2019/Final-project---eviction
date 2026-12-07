"""Descriptive sensitivity review of frozen predictions; no model fitting."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/denominator_alert_review_v1'
PRED=ROOT/'output/martian_step4_v1/all_predictions.csv'
MODELS=['MARTIAN','trailing6','hist_gradient_boosting','random_forest']
POLICIES=['fixed2021_rate','released_rate','released_upper_exposure','released_floor100','released_floor250','count_priority']
TARGETS=[(1,0),(1,2),(2,0),(2,2)]


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def table(frame,columns):
    rows=['| '+' | '.join(label for _,label in columns)+' |','| '+' | '.join('---' for _ in columns)+' |']
    for r in frame.to_dict('records'):
        vals=[]
        for key,_ in columns:
            value=r[key]
            vals.append(value.date().isoformat() if isinstance(value,pd.Timestamp) else f'{value:.3f}' if isinstance(value,float) else str(value))
        rows.append('| '+' | '.join(vals)+' |')
    return '\n'.join(rows)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    spec={'created':'2026-12-07','scope':'Denominator/alert review only; no new neural training',
        'status':'Exploratory post-hoc sensitivity, after examining step4; not a new untouched test',
        'frozen_predictions_sha256':sha(PRED),
        'denominator_history_sha256':sha(OUT/'renter_estimates_2021_2024.csv'),
        'methods':MODELS,'policies':POLICIES,'views':['level','emerging'],'capacity':[3,5],
        'selection_rules':['forced_k','positive_excess','predicted_1case_rate2','predicted_2case_rate2'],
        'event_targets':[{'minimum_excess_cases':a,'minimum_excess_per1000':b} for a,b in TARGETS],
        'common_cohort':'Positive fixed2021 AND positive released exposure, finite MOEs; otherwise preserve counts but exclude from paired rate comparisons',
        'event_reference':'Frozen latest available trailing-three filing mean, not the actual immediately preceding three months',
        'denominator_release_policy':'Most recent of 2021/2022/2023/2024 published by origin first day; no interpolation',
        'rate_truth':'Observed target cases divided by the released ACS estimate; a proxy with exposure uncertainty',
        'upper_exposure':'N+MOE90 denominator scenario, not a confidence bound for filing risk',
        'floors':'Priority-score scenarios using max(N,100/250); not literal rates, not validated exclusion rules',
        'ties':'Descending score, ascending GEOID',
        'policy_selection':'No winner selected for deployment from these reused outcomes'}
    path=ROOT/'denominator_alert_review_v1_spec.json'
    if path.exists():assert json.loads(path.read_text())==spec,'Inputs or review specification changed; version the review'
    else:path.write_text(json.dumps(spec,indent=2))
    raw=pd.read_csv(PRED,dtype={'GEOID':str})
    data=raw[raw.model.isin(MODELS)].copy()
    assert np.isfinite(data[['predicted','actual','reference_trailing3']].to_numpy()).all() and (data.predicted>=0).all()
    history=pd.read_csv(OUT/'renter_estimates_2021_2024.csv',dtype={'GEOID':str})
    history['public_release']=pd.to_datetime(history.public_release)
    assert len(history)==792 and history.groupby('acs_year').GEOID.nunique().eq(198).all()
    old=history[history.acs_year==2021].set_index('GEOID')
    original_selected=pd.read_csv(ROOT/'output/martian_step4_v1/selected_top3_with_denominator_context.csv',dtype={'GEOID':str})
    group=['sensitivity','paper_gap_months','model','origin']
    metrics=[];selections=[];coverage=[];excluded=[];replay_checks=0
    for key,frame in data.groupby(group,sort=True):
        frame=frame.sort_values('GEOID').reset_index(drop=True)
        info=dict(zip(group,key));origin=pd.Timestamp(info['origin']+'-01')
        year=int(history.loc[history.public_release<=origin,'acs_year'].max())
        current=history[history.acs_year==year].set_index('GEOID')
        ids=frame.GEOID.to_numpy()
        n0=old.loc[ids,'renter_households'].to_numpy(float)
        m0=old.loc[ids,'renter_households_moe90'].to_numpy(float)
        n=current.loc[ids,'renter_households'].to_numpy(float)
        moe=current.loc[ids,'renter_households_moe90'].to_numpy(float)
        assert (current.loc[ids,'public_release']<=origin).all()
        if origin<pd.Timestamp('2026-01-29'):assert year==2023
        else:assert year==2024
        # Independently replay the original forced top3 before restricting the paired cohort.
        frozen=frame[n0>0].copy()
        for view in ['level','emerging']:
            value=frozen.predicted if view=='level' else frozen.predicted-frozen.reference_trailing3
            score=value.to_numpy()*1000/old.loc[frozen.GEOID,'renter_households'].to_numpy(float)
            indexes=np.lexsort((frozen.GEOID.to_numpy(),-score))[:3]
            replay=set(frozen.GEOID.iloc[indexes])
            saved=original_selected
            for field,value in info.items():saved=saved[saved[field]==value]
            assert replay==set(saved.loc[saved.view==view,'GEOID'])
            replay_checks+=1
        valid=(n0>0)&(n>0)&np.isfinite(m0)&np.isfinite(moe)
        if info['model']=='MARTIAN':
            coverage.append(info|{'original_count_rows':len(frame),'common_rate_rows':int(valid.sum()),
                'excluded_rows':int((~valid).sum()),'released_acs_year':year})
            for index in np.flatnonzero(~valid):
                excluded.append(info|{'GEOID':ids[index],'old_renters':n0[index],
                    'released_renters':n[index],'actual':float(frame.actual.iloc[index]),
                    'predicted':float(frame.predicted.iloc[index]),'reason':'Nonpositive exposure or unavailable exposure MOE; count forecast retained in frozen source'})
        frame=frame[valid].reset_index(drop=True)
        n0=n0[valid];m0=m0[valid];n=n[valid];moe=moe[valid];ids=ids[valid]
        pred=frame.predicted.to_numpy();actual=frame.actual.to_numpy();reference=frame.reference_trailing3.to_numpy()
        delta=pred-reference;actual_delta=actual-reference
        actual_positive=np.maximum(actual_delta,0)
        actual_positive_rate=1000*actual_positive/n
        actual_rate=1000*actual/n
        actual_growth_rate=1000*actual_delta/n
        events={f'e{a}_r{b}':(actual_delta>=a)&(1000*actual_delta/n>=b) for a,b in TARGETS}
        for policy in POLICIES:
            if policy=='fixed2021_rate':denom=n0;underlying=n0;error=m0
            else:
                underlying=n;error=moe
                denom=n+moe if policy=='released_upper_exposure' else np.maximum(n,100) if policy=='released_floor100' else np.maximum(n,250) if policy=='released_floor250' else n
            for view in ['level','emerging']:
                numerator=pred if view=='level' else delta
                scores=numerator if policy=='count_priority' else 1000*numerator/denom
                ordering=np.lexsort((ids,-scores))
                rules=['forced_k'] if view=='level' else ['forced_k','positive_excess','predicted_1case_rate2','predicted_2case_rate2']
                for rule in rules:
                    gate=np.ones(len(frame),dtype=bool) if rule=='forced_k' else delta>0 if rule=='positive_excess' else (delta>=1)&(1000*delta/n>=2) if rule=='predicted_1case_rate2' else (delta>=2)&(1000*delta/n>=2)
                    eligible=ordering[gate[ordering]]
                    for capacity in [3,5]:
                        selected=eligible[:capacity]
                        assert len(selected)<=capacity
                        if rule=='forced_k':assert len(selected)==capacity
                        record=info|{'released_acs_year':year,'policy':policy,'view':view,'rule':rule,
                            'capacity':capacity,'eligible_tracts':len(frame),'selected_count':len(selected),
                            'mean_selected_renters':float(underlying[selected].mean()) if len(selected) else np.nan,
                            'share_selected_renters_below100':float((underlying[selected]<100).mean()) if len(selected) else np.nan,
                            'share_selected_moe_exceeds_estimate':float((error[selected]>underlying[selected]).mean()) if len(selected) else np.nan,
                            'share_selected_prediction_below_one':float((pred[selected]<1).mean()) if len(selected) else np.nan,
                            'captured_excess_cases':float(actual_positive[selected].sum()),
                            'total_excess_cases':float(actual_positive.sum()),
                            'excess_case_capture':float(actual_positive[selected].sum()/actual_positive.sum()) if actual_positive.sum()>0 else np.nan,
                            'excess_rate_capture':float(actual_positive_rate[selected].sum()/actual_positive_rate.sum()) if actual_positive_rate.sum()>0 else np.nan}
                        actual_score=actual_rate if view=='level' else actual_growth_rate
                        actual_top=set(np.lexsort((ids,-actual_score))[:capacity])
                        record['actual_rate_topk_overlap']=len(set(selected)&actual_top)/capacity
                        for label,event in events.items():
                            tp=int(event[selected].sum())
                            record[label+'_events']=int(event.sum());record[label+'_hits']=tp
                            record[label+'_precision']=tp/len(selected) if len(selected) else np.nan
                            record[label+'_recall']=tp/int(event.sum()) if event.sum() else np.nan
                        metrics.append(record)
                        if capacity==3:
                            for rank,index in enumerate(selected,1):
                                selections.append(info|{'policy':policy,'view':view,'rule':rule,'rank':rank,
                                    'GEOID':ids[index],'predicted':float(pred[index]),'actual':float(actual[index]),
                                    'reference_trailing3':float(reference[index]),'expected_excess_cases':float(delta[index]),
                                    'actual_excess_cases':float(actual_delta[index]),'rank_score':float(scores[index]),
                                    'fixed2021_renters':float(n0[index]),'released_renters':float(n[index]),
                                    'released_moe90':float(moe[index]),'released_acs_year':year,
                                    'predicted_rate_per1000_released':float(1000*pred[index]/n[index]),
                                    'expected_excess_per1000_released':float(1000*delta[index]/n[index])})
    metrics=pd.DataFrame(metrics);selected=pd.DataFrame(selections)
    assert len(metrics)==17280 and replay_checks==576
    metrics.to_csv(OUT/'origin_policy_metrics.csv',index=False)
    selected.to_csv(OUT/'selected_top3_context.csv',index=False)
    pd.DataFrame(coverage).to_csv(OUT/'cohort_coverage.csv',index=False)
    pd.DataFrame(excluded).to_csv(OUT/'excluded_rate_rows.csv',index=False)
    summary=[]
    keys=['sensitivity','paper_gap_months','model','policy','view','rule','capacity']
    for key,frame in metrics.groupby(keys):
        item=dict(zip(keys,key))
        item.update({'origins':len(frame),'mean_selected_count':float(frame.selected_count.mean()),
            'zero_selection_origins':int(frame.selected_count.eq(0).sum()),
            'mean_excess_case_capture':float(frame.excess_case_capture.mean()),
            'mean_excess_rate_capture':float(frame.excess_rate_capture.mean()),
            'mean_actual_rate_topk_overlap':float(frame.actual_rate_topk_overlap.mean()),
            'mean_share_renters_below100':float(frame.share_selected_renters_below100.mean()),
            'mean_share_moe_exceeds_estimate':float(frame.share_selected_moe_exceeds_estimate.mean()),
            'mean_share_prediction_below_one':float(frame.share_selected_prediction_below_one.mean())})
        candidates=selected
        for column,value in item.items():
            if column in ['sensitivity','paper_gap_months','model','policy','view','rule']:
                candidates=candidates[candidates[column]==value]
        item['distinct_top3_tracts']=candidates.GEOID.nunique()
        for a,b in TARGETS:
            label=f'e{a}_r{b}'
            hits=int(frame[label+'_hits'].sum());events=int(frame[label+'_events'].sum());alerts=int(frame.selected_count.sum())
            item[label+'_mean_recall']=float(frame[label+'_recall'].mean())
            item[label+'_micro_recall']=hits/events if events else np.nan
            item[label+'_micro_precision']=hits/alerts if alerts else np.nan
            item[label+'_hits']=hits;item[label+'_events']=events
        summary.append(item)
    summary=pd.DataFrame(summary)
    summary.to_csv(OUT/'policy_summary.csv',index=False)
    assert sha(PRED)==spec['frozen_predictions_sha256']
    checks={'status':'passed','no_models_fitted':True,'original_predictions_unchanged':True,
        'legacy_top3_replays':replay_checks,'origin_policy_rows':len(metrics),
        'paired_origin_groups':len(coverage),'release_dates_respected':True,
        'selection_capacity_respected':True,'scope':'Exploratory diagnostics, not policy validation or new model performance claims'}
    (OUT/'checks.json').write_text(json.dumps(checks,indent=2))
    report(history,summary,pd.DataFrame(coverage))
    print(json.dumps(checks,indent=2))


def report(history,summary,coverage):
    primary=summary[(summary.sensitivity=='full_11_labor')&(summary.paper_gap_months==3)&(summary.model=='MARTIAN')&(summary.capacity==3)&(summary.view=='emerging')]
    forced=primary[primary.rule=='forced_k'].copy()
    forced['case_capture_pct']=100*forced.mean_excess_case_capture
    forced['rate_capture_pct']=100*forced.mean_excess_rate_capture
    forced['small_share_pct']=100*forced.mean_share_renters_below100
    example=history[history.GEOID=='09009180602'].sort_values('acs_year')
    text='''# Denominator and alert review

Completed December 7, 2026. This session covers the denominator and alert checks requested before further neural training. No model was refitted; step 4 forecasts, weights and primary scores are preserved. These are exploratory sensitivities on already examined outcomes, not a new untouched test or a validated resource-allocation policy.

## What was checked

Four methods (MARTIAN, six-month average, random forest and histogram gradient boosting), both input versions, all three target gaps, sustained-level and emerging-increase views, and capacities of three/five areas. Each policy comparison uses the same positive-exposure cohort within an issue month. Actual cases remain single-month counts. Increase means excess above the frozen latest available three-month mean; that mean can end several months before the target.

## Updated exposure data

Acquired official 2022 and 2023 ACS B25003 renter estimates and 90% margins of error for all 198 study tracts. Combined with the preserved 2021/2024 snapshots, this supplies four annual published snapshots, not monthly household counts. The 2023 snapshot was published December 12, 2024; use it for May 2025-January 2026 issue dates. The 2024 snapshot was published January 29, 2026; first use it at the February 2026 issue date. The 2022 snapshot was published December 7, 2023 and is retained for context.

Official release schedules: [2022](https://www.census.gov/programs-surveys/acs/news/data-releases/2022/release-schedule.html), [2023](https://www.census.gov/programs-surveys/acs/news/data-releases/2023/release-schedule.html), [2024](https://www.census.gov/programs-surveys/acs/news/data-releases/2024/release-schedule.html). Downloads, retrieval times and SHA256 hashes are under data/denominator_review; selected estimates are in renter_estimates_2021_2024.csv.

Example tract 09009180602:

'''
    text+=table(example,[('acs_period','Survey period'),('renter_households','Renter estimate'),('renter_households_moe90','MOE90'),('public_release','Public release')])
    text+='''

Its May 2025 MARTIAN nowcast of 0.659 cases converts to roughly 82.4 cases per 1,000 using the frozen older estimate of 8, but about 8.45 using the already-published estimate of 78. The target had one filing. A one-case excess fails the original two-case event rule even though it can matter locally. The annual estimates use overlapping five-year survey windows; differences are not a demonstrated annual population-growth series. MOEs belong to the renter estimates, not the model forecasts. These are current downloads of historical vintages; post-release corrections have not been reconstructed, so they do not guarantee the exact bytes visible at a historical issue date.

## Ranking sensitivity: following-month primary forecast

Every row below selects exactly three candidates, without changing predicted case counts. Capture percentages are mean shares of observed positive case excess and positive rate excess across the nine primary issue months. They represent different planning goals: absolute case volume and proportional pressure. Rates use the released ACS estimate as a proxy, not a known actual household count.

'''
    text+=table(forced,[('policy','Ranking policy'),('case_capture_pct','Excess cases captured %'),('rate_capture_pct','Excess rate captured %'),('small_share_pct','Selected <100 renters %'),('e1_r2_mean_recall','Recall: >=1 excess case and >=2/1,000'),('e2_r2_mean_recall','Recall: >=2 excess cases and >=2/1,000')])
    text+='''

fixed2021_rate reproduces the old exposure rule on the shared comparison cohort. released_rate uses the estimate published by the issue date. released_upper_exposure divides by estimate+MOE: this is a conservative exposure scenario, not a confidence bound for risk. released_floor100/250 use artificial exposure floors and are priority-score sensitivities, not literal filing rates or validated minimum-area rules. count_priority ranks raw expected excess cases instead of a rate. No small area is permanently removed by an exposure floor.

## Ranking versus qualifying alerts

Forced top-three lists always fill capacity, including when forecasts do not meet an alert threshold. The alternatives below allow fewer than three: positive expected excess; or at least one/two expected excess cases AND two per 1,000 using released exposure. Point forecasts are expected counts, not event probabilities. These cutoffs are illustrations, not evidence that a person or area needs no help when below a cutoff.

'''
    gates=primary[primary.policy=='released_rate']
    text+=table(gates,[('rule','Selection rule'),('mean_selected_count','Mean areas selected'),('zero_selection_origins','Months with no selections'),('e1_r2_mean_recall','One-case event recall'),('e2_r2_mean_recall','Two-case event recall'),('e1_r2_micro_precision','One-case event precision')])
    text+='''

Recall and precision are fractions from 0 to 1 (0.01 means 1%). Precision concerns selected areas with an observed qualifying increase, not count accuracy or individual eviction probability. Recall is averaged over origins with qualifying observed events, including zero recall when no area was selected. Aggregate precision counts all selected areas; it is undefined when there are no selections. Four observed-event definitions (one/two excess cases, with/without a two-per-1,000 requirement) are saved. Do not judge warning usefulness solely from the earlier two-case threshold or select a preferred cutoff by maximizing these reused test scores.

## Coverage, interpretation and next decisions

Paired comparisons require positive old and released renter estimates and available MOEs for all policies, including count_priority. Excluded rate rows retain actual and predicted counts in excluded_rate_rows.csv and in the frozen source. This common-cohort restriction is for comparison fairness; a missing/zero exposure is not zero housing need. cohort_coverage.csv reports every affected issue month and horizon. Feature-missing tracts already absent from step 4 are not restored by changing the rate denominator.

The review separates stale exposure, uncertain small-area estimates, the count-versus-proportion objective, and the forced-list/event-definition mismatch. It does not establish intervention effects, household eviction probabilities or the best professional allocation rule. No source forecast, model weight or benchmark score was corrected, and 211 remains deferred.

Before using alerts, decide which planning quantities should be visible together: expected case count, rate with its denominator/vintage/uncertainty, baseline, and expected change. Preserve small-area visibility with uncertainty context rather than silently labeling missing or imprecise rates as low need. Treat any floor or threshold as a declared sensitivity until the intended outreach goal is agreed. Further neural seeds/ablations/transfer were deferred at the user's request for this session.

Reproduce in order with scripts/acquire_denominator_history.py, scripts/review_denominators_alerts.py, scripts/enrich_denominator_review.py and scripts/verify_denominator_review.py in the existing ARM64 .venv. Scope/settings are frozen in denominator_alert_review_v1_spec.json. Outputs under output/denominator_alert_review_v1 include policy_summary.csv, origin_policy_metrics.csv, selected_top3_context.csv, cohort_coverage.csv, excluded_rate_rows.csv and checks.json. The old rate shortlist is independently replayed 576 times; the original prediction file hash is checked unchanged.
'''
    (ROOT/'DENOMINATOR_ALERT_REVIEW_RESULTS.md').write_text(text,encoding='utf-8')


if __name__=='__main__':main()
