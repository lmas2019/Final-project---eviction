"""Write the evidence-based step 4 report after independent verification."""
import json
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'output/martian_step4_v1'


def table(frame, columns):
    lines=['| '+' | '.join(label for _,label in columns)+' |',
           '| '+' | '.join('---' for _ in columns)+' |']
    for row in frame.to_dict('records'):
        values=[]
        for key,_ in columns:
            value=row[key]
            values.append(f'{value:.3f}' if isinstance(value,float) else str(value))
        lines.append('| '+' | '.join(values)+' |')
    return '\n'.join(lines)


def main():
    assert json.loads((OUT/'independent_verification.json').read_text())['status']=='passed'
    metrics=pd.read_csv(OUT/'summary_metrics.csv')
    registry=pd.read_csv(OUT/'training_registry.csv')
    primary=metrics[metrics.sensitivity=='full_11_labor']
    sections=['''# MARTIAN step 4: chronological benchmark evaluation

Completed December 1, 2026. This is a single-seed, retrospective New Haven County adaptation of the Dallas method. Step 4 is complete; repeated seeds, branch ablations and geographic transfer remain step 5. It is not an exact Dallas-data reproduction or a prospectively issued forecast.

## Evaluation design

Every prediction is compared with the actual count for one target calendar month. Moving averages are comparison methods and alert references, not smoothed outcomes.

Ten methods were evaluated on identical tract/origin keys within each input version and horizon: latest available filings, trailing-three and trailing-six averages, previous-year same-target-month filings, ridge, random forest, histogram gradient boosting, flat MLP, single LSTM and MARTIAN. Architecture, dates and hyperparameters were fixed before evaluating test predictions. Ridge alpha was chosen from the recorded four-value grid using fold validation only. Seed 1710 was fixed; no best-seed selection, post-hoc correction, test-driven tuning or dashboard model replacement was performed.

Each model was fitted once at each three-month block's start, with expanding historical training data and the latest three eligible, label-available validation origins. Weights and training-only scalers stayed fixed within a block; input histories updated at each origin. Every neural model used validation early stopping, up to 200 epochs, patience 10 and best-weight restoration. Available outcomes come from a saved retrospective source; historical publication lags are assumptions and revisions are not reconstructed. Earlier project analyses examined these historical periods, so interpret this as exploratory retrospective validation.

## Timing and coverage

The six filing months end two months before the issue month; labor ends three months before it. Consequently the paper's gap labels must not be mistaken for months after issuance:

| Paper gap | Interpretation from issue date |
| --- | --- |
| 1 | Prior-month nowcast |
| 2 | Issue-month forecast |
| 3 | Following-month forecast |

Five planned test blocks span issue months May 2025 through July 2026. The primary eleven-labor-feature model has nine eligible origins (May-December 2025 and July 2026), 1,725 predictions per horizon per method, and four nonempty folds. January-June 2026 are excluded because October 2025 unemployment is missing. Some folds are partial, so both equal-fold and pooled metrics are saved.

The employment-only sensitivity retains ten labor variables and all fifteen issue months, yielding 2,862 predictions per horizon per method and five nonempty folds. ACS percentage denominators are undefined for six 2021-vintage and nine 2024-vintage tracts, leaving 192 and 189 complete cases respectively. They are not filled with zeros. Coverage counts refer to tract/month examples, not independent households.

There are 270 completed method/fold jobs and 137,610 saved predictions across both input versions, all methods and all horizons. Independent checks verified equality of outcomes to the acquired source, common keys, date alignment, missingness, neural output bounds, recomputed RMSE and all twelve locked source hashes. Source reporting completeness and geocoding remain limitations.

## Primary results

The author-style score averages count RMSE and Spearman over nonempty folds. Pooled RMSE/MAE weight tract/month examples equally. Mean origin Spearman measures geographic count ranking within each issuance. Rate metrics use cases per 1,000 fixed 2017-2021 renter-occupied households; these are filing rates, not household eviction probabilities.
''']
    overview=[]
    labels={1:'Prior-month nowcast',2:'Issue-month forecast',3:'Following-month forecast'}
    for gap in [1,2,3]:
        rows=primary[primary.paper_gap_months==gap].set_index('model')
        overview.append({'timing':labels[gap],'MARTIAN':float(rows.loc['MARTIAN','author_mean_fold_rmse']),
            'trailing6':float(rows.loc['trailing6','author_mean_fold_rmse']),
            'event_recall':float(rows.loc['MARTIAN','mean_emerging_top3_event_recall'])})
    intro='## Main findings\n\n'+table(pd.DataFrame(overview),[('timing','Target timing'),('MARTIAN','MARTIAN mean-fold RMSE'),('trailing6','Trailing-six mean-fold RMSE'),('event_recall','MARTIAN increase-event recall @3')])
    intro+='\n\nThe following-month result shows no consistent count-error advantage over the six-month average in this first seed. The predeclared mean-fold RMSE is slightly worse for MARTIAN; pooled RMSE is fractionally better, while MAE is worse. All three summaries are retained below. The rate-ranked emerging lists also require review: tiny, uncertain household estimates can dominate them, and the illustrative two-case event rule excludes a one-case increase in a small area. These are separate issues from fitting the neural network. The locked comparison and the post-hoc reliability audit are both retained.\n\n'
    sections[0]=sections[0].replace('## Evaluation design',intro+'## Evaluation design')
    columns=[('model','Method'),('author_mean_fold_rmse','Mean fold RMSE'),('rmse','Pooled RMSE'),
        ('mae','MAE'),('mean_origin_spearman','Mean origin Spearman'),
        ('rate_mae_per1000','Rate MAE / 1,000')]
    first_fold=pd.read_csv(OUT/'planned_folds.csv')
    first_fold=first_fold[(first_fold.sensitivity=='full_11_labor')&(first_fold.fold_id=='2025-05')]
    sections.append('First-block split sizes (fit date May 1, 2025); later folds expand training chronologically:\n\n'+table(first_fold,[('paper_gap_months','Gap'),('training_rows','Training rows'),('validation_rows','Validation rows'),('test_rows','Test rows'),('validation_origins','Validation issue months')]))
    for gap in [1,2,3]:
        frame=primary[primary.paper_gap_months==gap].sort_values('author_mean_fold_rmse')
        sections.append(f'### Gap {gap}\n\n'+table(frame,columns))
    sections.append('## Comparison with simple history\n')
    for gap in [1,2,3]:
        frame=primary[primary.paper_gap_months==gap].set_index('model')
        m=frame.loc['MARTIAN']
        t=frame.loc['trailing6']
        change=100*(m.author_mean_fold_rmse/t.author_mean_fold_rmse-1)
        word='higher' if change>=0 else 'lower'
        sections.append(f'Gap {gap}: MARTIAN mean-fold RMSE is {m.author_mean_fold_rmse:.3f}, versus {t.author_mean_fold_rmse:.3f} for trailing-six ({abs(change):.1f}% {word}). MARTIAN pooled prediction-minus-actual bias is {m.bias_predicted_minus_actual:.3f} cases per tract/month.')
    sections.append('''## Geographic planning diagnostics

All top-three/top-five lists rank by filing rate per 1,000 fixed renter households to reduce tract-size bias. Emerging lists rank the predicted rate increase over the latest available trailing-three filing mean, frozen at issuance. Sustained level and emerging increase lists are separate diagnostics; no intervention type is inferred.

The illustrative increase event requires at least two additional cases AND two additional cases per 1,000 renters above that reference. This threshold is not a validated definition of need. Overlap measures exact agreement with the actual top three; event recall measures how many qualifying increases are covered by three alerts. A zero is a measured failure, while an origin with no qualifying events has undefined recall and is omitted from that recall mean. Ties are resolved by GEOID. These are retrospective diagnostics, not demonstrated warning time or prevention benefits.
''')
    planning_columns=[('paper_gap_months','Gap'),('model','Method'),('mean_rate_spearman','Rate Spearman'),
        ('mean_level_top3_overlap','Level top-3 overlap'),('mean_emerging_top3_overlap','Increase top-3 overlap'),
        ('mean_emerging_top3_event_recall','Increase-event recall @3')]
    sections.append(table(primary[primary.model.isin(['MARTIAN','trailing6','ridge','random_forest','hist_gradient_boosting'])].sort_values(['paper_gap_months','model']),planning_columns))
    reliability=pd.read_csv(OUT/'shortlist_reliability_summary.csv')
    reliability=reliability[(reliability.sensitivity=='full_11_labor')&(reliability.model=='MARTIAN')&(reliability.view=='emerging')]
    sections.append('''## Reliability of rate-based shortlists

A post-hoc context audit preserves every registered prediction, ranking and threshold. Tiny renter denominators can dominate the rate lists. For example, tract 09009180602 has a 2017-2021 renter estimate of 8 with a 90% margin of error of 16. The May 2025 MARTIAN nowcast of 0.659 filings above a zero reference becomes about 82 expected additional cases per 1,000 estimated renters; the actual target was one filing. That single filing does not meet the illustrative two-case event threshold. Thus a zero threshold-event recall is conditional on that definition and does not by itself resolve whether support would be worthwhile there.

The later renter estimate is 122 with a margin of error of 76, but it was not yet published at that May 2025 issue date. These are uncertain survey estimates; their difference is not proof of actual population growth. Keep count, denominator, vintage and uncertainty visible beside a rate. A low-exposure flag below 100 is descriptive, not a new exclusion rule. Lists select exactly three candidates even when none meets the predicted-event threshold; a future operational policy should review abstention as well as exposure reliability.
''')
    sections.append(table(reliability,[('paper_gap_months','Gap'),('share_denominator_below100','Selected share with <100 renters'),('share_denominator_moe_exceeds_estimate','Selected share with MOE > estimate'),('share_prediction_below_one_case','Selected share forecasting <1 case')]))
    sections.append('See selected_top3_with_denominator_context.csv and shortlist_reliability_summary.csv. The audit shows denominators from the two archived released vintages as context without reranking; it does not reconstruct intermediate annual releases. Step 5 should review intervening ACS vintages, exposure uncertainty and the goal-alignment of event thresholds; revisions must be separately labeled rather than replacing this locked result.')
    sections.append('''## Employment-only sensitivity

The full fifteen-month sensitivity scores cover additional months and must not be compared directly to nine-month primary scores as evidence of feature benefit. `employment_sensitivity_on_primary_keys.csv` evaluates every employment-only method on exactly the primary keys. The table below compares pooled RMSE on those matched keys. Dropping unemployment also changes the eligible training/validation histories, so this is not an isolated causal effect or the paired branch ablation planned in step 5.
''')
    matched=pd.read_csv(OUT/'employment_sensitivity_on_primary_keys.csv')
    selected=matched[matched.model=='MARTIAN'].copy()
    selected=selected.merge(primary[primary.model=='MARTIAN'][['paper_gap_months','rmse']],on='paper_gap_months',suffixes=('_employment','_primary'))
    sections.append(table(selected,[('paper_gap_months','Gap'),('rmse_primary','Primary pooled RMSE'),('rmse_employment','Employment-only pooled RMSE, same keys')]))
    sections.append('''All sensitivity scores and per-origin/metro/tract-size errors are in the saved tables. Descriptive paired-origin bootstrap differences against each benchmark are saved in `paired_origin_bootstrap.csv`; their percentile ranges do not account fully for serial dependence, few observed months or model fitting uncertainty and must not be presented as formal evidence of generalization.

## Training and limitations
''')
    neural=registry[registry.epochs.notna()]
    sections.append(f'The {len(neural)} neural fits ran between {int(neural.epochs.min())} and {int(neural.epochs.max())} epochs. Every seed/model/fold checkpoint, training history, scaler and selected ridge alpha is retained. The sigmoid output constrains neural forecasts to the training target range, so counts above the training maximum cannot be produced. Training-range exceedances and raw negative ridge predictions are reported rather than corrected.')
    negative=primary[primary.model=='ridge'][['paper_gap_months','negative_predictions']]
    sections.append(table(negative,[('paper_gap_months','Gap'),('negative_predictions','Negative ridge predictions retained')]))
    sections.append('''The author repository omits `myutils`, original preprocessing, data and environment versions. ACS inputs are derived from acquired detailed cells; direct numeric agreement with original subject-table exports is still pending. Split and timing logic are documented reconstructions. This experiment uses two archived ACS vintages rather than all historical annual releases. Under these block dates and validation windows, training origins all use the older ACS vintage; 2024 ACS first appears in later validation/test inputs. In particular, the primary July 2026 test follows a May fit using only older complete histories. This is a covariate-shift test as well as a later-period forecast. A jump caused by a newly released ACS estimate must not be interpreted automatically as new housing distress. A paired fixed-2021-vintage sensitivity should be examined in step 5. The short and incomplete primary calendar, repeated tract observations, shared metro predictors, possible source revisions and missing ACS ratios limit interpretation. Count accuracy and emerging-increase capture can disagree; a low RMSE alone does not establish usefulness for outreach.

The expanded Dallas benchmark suite (SVR, XGBoost, LightGBM, GRU, TabNet) is not included. The agreed minimum suite is complete. 211 is excluded throughout.

## Reproduction and next step

Run `scripts/evaluate_martian_step4.py` in `.venv-martian-x64` to resume completed jobs, then `scripts/verify_martian_step4.py`, `scripts/audit_martian_shortlists.py` and this report generator. For optional faster workers, reproduce the cache and data-thread equivalence checks with verify_martian_fold_cache.py and verify_martian_threadpool.py. The disjoint-model worker helper can run separate method groups concurrently, with one final `--summarize-only` aggregation after all workers finish. The cached loader was verified exactly equal to the original inputs/scalers. Later workers bounded the data-loader thread pool to two after a shuffled 20-epoch check showed zero weight difference; minibatches and training rules were unchanged. Computational step grouping and LSTM unrolling were tested but not enabled. The original training runner and manifest are preserved. A JSON-boolean export fix and resume compatibility patch are documented with original/patched hashes and a diff in reporting_fix_provenance.json; no fitted weights, predictions or metric definitions changed. The run manifest locks code/spec hashes, seed, models and metric definitions; installed versions are in `requirements-martian-lock.txt`. Recorded wall times include a tool/device interruption and should not be treated as a computation-speed benchmark.

Results are under `output/martian_step4_v1/`: `summary_metrics.csv`, `fold_metrics.csv`, `origin_metrics.csv`, `planning_metrics_by_origin.csv`, `subgroup_metrics.csv`, `all_predictions.csv`, `training_registry.csv`, `evaluation_checks.json` and `independent_verification.json`, plus individual checkpoints and histories. These generated artifacts stay local under existing Git ignore rules.

Next is step 5: specify the exposure/ACS-vintage and alert-definition sensitivities, then repeat the predefined seeds, compare paired branch ablations and perform the geographic transfer check before final replication conclusions or dashboard integration. Preserve this locked comparison when exploring revised metrics. Do not pick a favored method from this first seed and call it settled.
''')
    (ROOT/'MARTIAN_STEP4_EVALUATION_RESULTS.md').write_text('\n\n'.join(sections)+'\n',encoding='utf-8')
    print('Saved MARTIAN_STEP4_EVALUATION_RESULTS.md')


if __name__=='__main__':
    main()
