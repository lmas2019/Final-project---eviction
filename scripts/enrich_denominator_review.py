"""Summarize the completed descriptive review and export a comparison figure."""
from pathlib import Path
import json
import os
import re
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/denominator_alert_review_v1'


def main():
    summary=pd.read_csv(OUT/'policy_summary.csv')
    selected=pd.read_csv(OUT/'selected_top3_context.csv',dtype={'GEOID':str})
    history=pd.read_csv(OUT/'renter_estimates_2021_2024.csv',dtype={'GEOID':str})
    old=history[history.acs_year==2021].set_index('GEOID')
    old_policy=selected.policy=='fixed2021_rate'
    n=np.where(old_policy,selected.fixed2021_renters,selected.released_renters)
    moe=np.where(old_policy,selected.GEOID.map(old.renter_households_moe90),selected.released_moe90)
    selected['relative_exposure_moe90']=moe/n
    keys=['sensitivity','paper_gap_months','model','policy','view','rule']
    uncertainty=[]
    for key,frame in selected.groupby(keys):
        uncertainty.append(dict(zip(keys,key))|{'selected_rows':len(frame),
            'mean_relative_moe90':float(frame.relative_exposure_moe90.mean()),
            'share_moe_over_half_estimate':float((frame.relative_exposure_moe90>.5).mean()),
            'share_moe_over_estimate':float((frame.relative_exposure_moe90>1).mean())})
    uncertainty=pd.DataFrame(uncertainty)
    uncertainty.to_csv(OUT/'selected_exposure_uncertainty.csv',index=False)
    primary=summary[(summary.sensitivity=='full_11_labor')&(summary.paper_gap_months==3)&(summary.model=='MARTIAN')&(summary.view=='emerging')&(summary.capacity==3)]
    forced=primary[primary.rule=='forced_k'].set_index('policy')
    old_r=forced.loc['fixed2021_rate'];new=forced.loc['released_rate'];count=forced.loc['count_priority']
    gate=primary[(primary.policy=='released_rate')&(primary.rule=='predicted_1case_rate2')].iloc[0]
    forced_all=primary[(primary.policy=='released_rate')&(primary.rule=='forced_k')].iloc[0]
    origin_metrics=pd.read_csv(OUT/'origin_policy_metrics.csv')
    bounds=[]
    grouping=['sensitivity','paper_gap_months','model','policy','view','rule','capacity']
    for key,frame in origin_metrics.groupby(grouping):
        record=dict(zip(grouping,key))
        for label in ['e1_r0','e1_r2','e2_r0','e2_r2']:
            events=frame[label+'_events'].to_numpy(float)
            denominator=np.where(events>0,events,np.nan)
            ceiling=np.minimum(frame.capacity.to_numpy(),events)/denominator
            used=np.minimum(frame.selected_count.to_numpy(),events)/denominator
            record[label+'_event_min']=int(events.min())
            record[label+'_event_max']=int(events.max())
            record[label+'_mean_capacity_ceiling']=float(np.nanmean(ceiling))
            record[label+'_mean_used_slots_ceiling']=float(np.nanmean(used))
        bounds.append(record)
    bounds=pd.DataFrame(bounds)
    bounds.to_csv(OUT/'capacity_context.csv',index=False)
    context=bounds[(bounds.sensitivity=='full_11_labor')&(bounds.paper_gap_months==3)&(bounds.model=='MARTIAN')&(bounds.policy=='released_rate')&(bounds.view=='emerging')&(bounds.rule=='forced_k')&(bounds.capacity==3)].iloc[0]
    ceiling=float(context.e1_r2_mean_capacity_ceiling)
    (OUT/'capacity_context_addendum.json').write_text(json.dumps({'scope':'Interpretation-only hindsight capacity bound added after initial diagnostics; no ranking/event/prediction change',
        'formula':'min(capacity, observed qualifying areas) / observed qualifying areas; undefined when no events',
        'warning':'This uses future outcomes only as a theoretical bound, never as a forecasting rule.'},indent=2))
    f=lambda value:f'{100*float(value):.2f}%'
    findings=f'''## Main findings

- **The exposure benchmark was stale.** For the example tract, an estimate of 78 renters was already published before the 2025 issue months. Using it instead of 8 reduces the displayed rate by about 90%, with exactly the same case forecast. The newer estimate still has a wide margin of error: 59, or about 76% of its point estimate.
- **Newer denominators help, but concentration remains.** In the primary following-month MARTIAN check, old-rate top-three lists capture {f(old_r.mean_excess_case_capture)} of observed positive case excess; released-rate lists capture {f(new.mean_excess_case_capture)}. Proportional-excess capture changes from {f(old_r.mean_excess_rate_capture)} to {f(new.mean_excess_rate_capture)}. All released-rate top-three selections still have fewer than 100 estimated renters. This does not establish that small areas should be excluded.
- **Counts and rates answer different planning questions.** Count-priority lists capture {f(count.mean_excess_case_capture)} of case excess, versus {f(new.mean_excess_case_capture)} for released rates, but proportional-excess capture is {f(count.mean_excess_rate_capture)} versus {f(new.mean_excess_rate_capture)}. These are descriptive tradeoffs on reused outcomes, not evidence for automatically replacing the user's rate priority with a count list.
- **A ranking is not a prediction of three qualifying surges.** Requiring at least one expected excess case and two per 1,000 selects {gate.mean_selected_count:.2f} areas per issue month on average, with no selections in {int(gate.zero_selection_origins)}/9 months. For the illustrative one-case observed event, aggregate precision changes from {f(forced_all.e1_r2_micro_precision)} for forced lists to {f(gate.e1_r2_micro_precision)}; mean event recall is {f(gate.e1_r2_mean_recall)}. With three slots, even perfect hindsight selection could cover only {f(ceiling)} on average because {int(context.e1_r2_event_min)}-{int(context.e1_r2_event_max)} areas qualify per month. Expected-count cutoffs are not calibrated event probabilities or validated need definitions.

![Case-volume versus proportional-pressure tradeoff](output/denominator_alert_review_v1/capture_tradeoff.png)

The figure fixes the model, forecast dates and capacity at three areas and changes only the priority rule. Both axes are retrospective capture measures; there is no established policy winner. Exposure floors are sensitivity scores, not literal risk rates.

'''
    path=ROOT/'DENOMINATOR_ALERT_REVIEW_RESULTS.md'
    text=path.read_text(encoding='utf-8')
    if '## Main findings' in text:
        text=re.sub(r'^## Main findings\n.*?(?=^## What was checked)',lambda match:findings,text,count=1,flags=re.M|re.S)
    else:
        text=text.replace('## What was checked',findings+'## What was checked',1)
    path.write_text(text,encoding='utf-8')
    os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.mplconfig'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    labels={'fixed2021_rate':'Frozen 2021 rate','released_rate':'Released estimate rate',
        'released_upper_exposure':'Estimate + MOE scenario','released_floor100':'Exposure floor 100',
        'released_floor250':'Exposure floor 250','count_priority':'Count priority'}
    offsets={'fixed2021_rate':(9,-18),'released_rate':(8,8),'released_upper_exposure':(8,-4),
        'released_floor100':(8,7),'released_floor250':(8,4),'count_priority':(-8,10)}
    fig,ax=plt.subplots(figsize=(9,5.5),layout='constrained')
    for policy,row in forced.iterrows():
        x=100*row.mean_excess_case_capture;y=100*row.mean_excess_rate_capture
        color='#b15b20' if policy=='count_priority' else '#156a89'
        ax.scatter(x,y,s=65,color=color,edgecolors='white',linewidths=.7,zorder=3)
        ax.annotate(labels[policy],(x,y),xytext=offsets[policy],textcoords='offset points',
            fontsize=9,ha='right' if policy=='count_priority' else 'left',color='#25303a')
    ax.set(xlabel='Mean observed positive case excess captured (%)',
        ylabel='Mean observed positive rate excess captured (%)',xlim=(0,7.1),ylim=(0,5.15))
    ax.set_title('Ranking rules trade case volume against proportional pressure',loc='left',fontsize=13,pad=18)
    ax.text(0,1.02,'Frozen MARTIAN | following-month target | 9 issue months | 3 candidates',transform=ax.transAxes,fontsize=9,color='#555555')
    ax.grid(alpha=.22,zorder=0)
    ax.spines[['top','right']].set_visible(False)
    fig.savefig(OUT/'capture_tradeoff.png',dpi=180)
    fig.savefig(OUT/'capture_tradeoff.svg')
    plt.close(fig)
    (OUT/'findings.json').write_text(json.dumps({'scope':'Exploratory; no policy winner',
        'primary_following_month':{'old_rate_case_capture':float(old_r.mean_excess_case_capture),
            'released_rate_case_capture':float(new.mean_excess_case_capture),
            'count_priority_case_capture':float(count.mean_excess_case_capture),
            'released_rate_proportional_capture':float(new.mean_excess_rate_capture),
            'count_priority_proportional_capture':float(count.mean_excess_rate_capture)}},indent=2))
    print('Added plain-language findings, relative exposure uncertainty and a tradeoff figure.')


if __name__=='__main__':main()
