"""Create-only rolling event-probability experiment, with chronological selection."""
from pathlib import Path
import hashlib
import json
import warnings
import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/event_probability_experiment_v1'
REPORT = ROOT / 'EVENT_PROBABILITY_RESULTS_V1.md'
SPEC_NAME = 'event_probability_experiment_v1_spec.json'
PANEL_NAME = 'output/model_panel/candidate_tract_month_panel.csv'
VALUES_NAME = 'output/planning_rankings/comparison_values_1month.csv'
MANIFEST_NAME = 'output/model_panel/panel_manifest.json'
INPUTS = [SPEC_NAME, PANEL_NAME, VALUES_NAME, MANIFEST_NAME,
          'output/panel_experiment_v2/evaluation_predictions.csv',
          'scripts/run_event_probability_experiment_v1.py']

def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()

def save_json(name, obj):
    with (OUT / name).open('x', encoding='utf-8') as f:
        json.dump(obj, f, indent=2)

def save_csv(name, frame):
    with (OUT / name).open('x', encoding='utf-8', newline='') as f:
        frame.to_csv(f, index=False)

def table(frame):
    lines = ['| ' + ' | '.join(frame.columns) + ' |', '| ' + ' | '.join(['---'] * len(frame.columns)) + ' |']
    for row in frame.itertuples(index=False, name=None):
        lines.append('| ' + ' | '.join(f'{v:.4f}' if isinstance(v, float) else str(v) for v in row) + ' |')
    return '\n'.join(lines)

def metrics(g):
    y = g.event.astype(int)
    p = g.probability
    return {'rows': len(g), 'events': int(y.sum()), 'event_rate': float(y.mean()),
            'mean_probability': float(p.mean()), 'Brier': float(brier_score_loss(y, p)),
            'log_loss': float(log_loss(y, p, labels=[0, 1])),
            'average_precision': float(average_precision_score(y, p)) if y.sum() else None,
            'ROC_AUC': float(roc_auc_score(y, p)) if y.nunique() == 2 else None}

def main():
    if OUT.exists() or REPORT.exists():
        raise SystemExit('Destination exists; refusing to overwrite. Use a separately specified new version.')
    warnings.simplefilter('error', ConvergenceWarning)
    spec = json.loads((ROOT / SPEC_NAME).read_text())
    groups = json.loads((ROOT / MANIFEST_NAME).read_text())['features']
    hashes = {p: sha(p) for p in INPUTS}
    panel = pd.read_csv(ROOT / PANEL_NAME, dtype={'GEOID': str})
    panel = panel[panel.eligible_common_comparison].copy()
    panel['origin_date'] = pd.to_datetime(panel.forecast_origin)
    panel['label_date'] = pd.to_datetime(panel.label_assumed_available_at)
    panel['required_increase_cases'] = np.maximum(2, 2 * panel.renter_households / 1000)
    panel['event'] = ((panel.target_rate_per1000_2021_renters - panel.filing_history_mean_3 >= 2 - 1e-9)
                      & (panel.target_filings - panel.filing_history_mean_3 * panel.renter_households / 1000 >= 2 - 1e-9))
    panel['tract_label'] = panel.GEOID.str[5:9] + '.' + panel.GEOID.str[9:]
    values = pd.read_csv(ROOT / VALUES_NAME, dtype={'GEOID': str})
    keys = ['GEOID', 'target_month']
    val_labels = panel[panel.target_month.between(spec['validation_start'], spec['validation_end'])].label_date
    assert val_labels.max() <= pd.Timestamp(spec['evaluation_start'] + '-01')
    audit = []
    settings = {name: {'kind': 'baseline'} for name in spec['baselines']}
    for group in spec['feature_groups']:
        for c in spec['C_candidates']:
            settings[f'logistic_{group}_C{c:g}'] = {'kind': 'logistic', 'group': group, 'C': c}

    def run(name, start, end, split):
        setting = settings[name]
        frames = []
        for month in sorted(panel.loc[panel.target_month.between(start, end), 'target_month'].unique()):
            test = panel[panel.target_month.eq(month)].copy()
            origin = test.origin_date.iloc[0]
            train = panel[(panel.target_month >= spec['training_start']) & (panel.origin_date < origin)
                          & (panel.label_date <= origin)]
            assert len(train) >= 384 and train.event.nunique() == 2
            pooled = float(train.event.mean())
            if name == 'pooled_event_frequency':
                probability = np.repeat(pooled, len(test))
            elif name == 'tract_shrunk_event_frequency':
                stats = train.groupby('GEOID').event.agg(['sum', 'count'])
                probability = np.array([(stats.loc[g, 'sum'] + 20 * pooled) / (stats.loc[g, 'count'] + 20)
                                        if g in stats.index else pooled for g in test.GEOID])
            else:
                features = groups[setting['group']] + ['renter_households', 'required_increase_cases']
                assert not set(features) & {'event', 'target_filings', 'GEOID', 'target_rate_per1000_2021_renters'}
                model = make_pipeline(StandardScaler(), LogisticRegression(C=setting['C'], solver='lbfgs', max_iter=5000))
                model.fit(train[features], train.event.astype(int))
                probability = model.predict_proba(test[features])[:, 1]
            assert np.isfinite(probability).all() and ((probability >= 0) & (probability <= 1)).all()
            keep = keys + ['forecast_origin', 'event', 'target_filings', 'renter_households',
                           'flag_high_denominator_uncertainty', 'tract_label']
            f = test[keep].copy()
            f['probability'] = probability
            f['model'] = name
            f['split'] = split
            f['training_rows'] = len(train)
            frames.append(f)
            audit.append({'split': split, 'model': name, 'target_month': month, 'forecast_origin': str(origin.date()),
                          'training_rows': len(train), 'training_events': int(train.event.sum()),
                          'training_event_rate': pooled, 'latest_training_target': train.target_month.max(),
                          'latest_training_label_available': str(train.label_date.max().date()),
                          'training_keys_sha256': hashlib.sha256(train[keys].to_csv(index=False).encode()).hexdigest()})
        return pd.concat(frames, ignore_index=True)

    OUT.mkdir()  # Create only; pre-existing destinations are never reused.
    validation = pd.concat([run(n, spec['validation_start'], spec['validation_end'], 'validation') for n in settings], ignore_index=True)
    vm = pd.DataFrame([{'model': n, **metrics(g)} for n, g in validation.groupby('model')])
    baseline = vm[vm.model.isin(spec['baselines'])].sort_values(['Brier', 'model']).iloc[0].model
    learned = vm[vm.model.str.startswith('logistic_')].sort_values(['Brier', 'model']).iloc[0].model
    selection = {'selected_baseline': baseline, 'selected_learned': learned, 'settings': settings[learned],
                 'basis': 'Validation Brier only, then model name', 'validation_labels_available_at': str(val_labels.max().date()),
                 'evaluation_start': spec['evaluation_start'], 'input_sha256': hashes}
    save_csv('validation_predictions.csv', validation)
    save_csv('validation_metrics.csv', vm)
    save_json('selection.json', selection)  # Written before any evaluation predictions.
    evaluation = pd.concat([run(n, spec['evaluation_start'], spec['evaluation_end'], 'evaluation')
                            for n in [*spec['baselines'], learned]], ignore_index=True)
    for _, g in evaluation.groupby('model'):
        assert set(map(tuple, g[keys].to_numpy())) == set(map(tuple, values[keys].to_numpy()))
        matched = g.merge(values[keys + ['event']], on=keys, suffixes=('', '_old'), validate='one_to_one')
        assert (matched.event == matched.event_old).all()
    evaluation = evaluation.merge(values[keys + ['onset', 'size_group']], on=keys, validate='many_to_one')
    save_csv('evaluation_predictions.csv', evaluation)
    save_csv('training_availability_audit.csv', pd.DataFrame(audit))
    em = pd.DataFrame([{'model': n, **metrics(g)} for n, g in evaluation.groupby('model')])
    save_csv('evaluation_metrics.csv', em)
    by_month = pd.DataFrame([{'model': n, 'target_month': m, **metrics(g)} for (n, m), g in evaluation.groupby(['model', 'target_month'])])
    save_csv('metrics_by_month.csv', by_month)
    save_csv('metrics_by_tract.csv', pd.DataFrame([{'model': n, 'GEOID': t, **metrics(g)} for (n, t), g in evaluation.groupby(['model', 'GEOID'])]))
    save_csv('metrics_by_size.csv', pd.DataFrame([{'model': n, 'size_group': s, **metrics(g)} for (n, s), g in evaluation.groupby(['model', 'size_group'])]))
    calibration = []
    edges = [0, .1, .2, .3, .5, 1]
    for n, g in evaluation.groupby('model'):
        for low, high in zip(edges[:-1], edges[1:]):
            z = g[(g.probability >= low) & (g.probability.le(high) if high == 1 else g.probability.lt(high))]
            calibration.append({'model': n, 'bin_low': low, 'bin_high': high, 'rows': len(z),
                                'mean_probability': float(z.probability.mean()) if len(z) else None,
                                'observed_event_rate': float(z.event.mean()) if len(z) else None})
    calibration = pd.DataFrame(calibration)
    save_csv('calibration_bins.csv', calibration)
    # Rankings compare probabilities with original point-forecast strategies on identical rows.
    ranking_summary = []
    selected_frames = []
    scenarios = [('primary', False), ('exclude_uncertain_no_refit', True)]
    for scenario, exclude in scenarios:
        e = evaluation[~evaluation.flag_high_denominator_uncertainty] if exclude else evaluation
        v = values[~values.flag_high_denominator_uncertainty] if exclude else values
        strategies = {n: (g, 'probability') for n, g in e.groupby('model')}
        for name in ['regression_count', 'regression_increase_count', 'regression_increase_rate', 'baseline_increase_rate']:
            strategies['original_' + name] = (v, name)
        for n, (pool, score) in strategies.items():
            for k in [3, 5]:
                selected = []
                tied = 0
                for month, g in pool.groupby('target_month'):
                    ordered = g.sort_values([score, 'GEOID'], ascending=[False, True])
                    z = ordered.head(k).copy()
                    tied += int(len(ordered) > k and abs(ordered.iloc[k][score] - ordered.iloc[k - 1][score]) <= 1e-9)
                    z['selection_score'] = z[score]
                    z['strategy'] = n
                    z['capacity'] = k
                    z['ranking_scenario'] = scenario
                    selected.append(z)
                z = pd.concat(selected, ignore_index=True)
                count_col = 'target_filings' if score == 'probability' else 'actual_count'
                ranking_summary.append({'scenario': scenario, 'strategy': n, 'capacity': k, 'slots': len(z),
                    'events_selected': int(z.event.sum()), 'events_total': int(pool.event.sum()),
                    'event_precision': float(z.event.mean()), 'event_recall': float(z.event.sum() / pool.event.sum()),
                    'onsets_selected': int(z.onset.sum()), 'onsets_total': int(pool.onset.sum()),
                    'case_capture': float(z[count_col].sum() / pool[count_col].sum()),
                    'boundary_tied_origins': tied, 'unique_tracts': int(z.GEOID.nunique()),
                    'smallest_quartile_slots': int(z.size_group.eq('Q1_smallest').sum())})
                selected_frames.append(z[keys + ['strategy', 'capacity', 'ranking_scenario', 'selection_score', 'event', 'onset']])
    ranks = pd.DataFrame(ranking_summary)
    save_csv('ranking_summary.csv', ranks)
    save_csv('selected_tracts.csv', pd.concat(selected_frames, ignore_index=True))
    save_csv('sensitivity_metrics_no_refit.csv', pd.DataFrame([
        {'model': n, **metrics(g)} for n, g in evaluation[~evaluation.flag_high_denominator_uncertainty].groupby('model')]))
    thresholds = []
    for n, g in evaluation.groupby('model'):
        z = g[g.probability >= .5]
        thresholds.append({'model': n, 'threshold': .5, 'alerts': len(z), 'true_events': int(z.event.sum()),
                           'precision': float(z.event.mean()) if len(z) else None,
                           'recall': float(z.event.sum() / g.event.sum()),
                           'empty_origins': int(g.target_month.nunique() - z.target_month.nunique())})
    thresholds = pd.DataFrame(thresholds)
    save_csv('fixed_probability_threshold.csv', thresholds)
    assert all(sha(p) == h for p, h in hashes.items())
    checks = {'input_sha256': hashes, 'source_inputs_unchanged': True, 'rows_per_evaluation_model': 544,
              'events_per_evaluation_model': 73, 'validation_rows_per_model': int(vm.rows.iloc[0]),
              'validation_selection_saved_before_evaluation': True, 'create_only': True}
    save_json('checks.json', checks)
    primary = ranks[(ranks.scenario == 'primary') & (ranks.capacity == 3)]
    display_cols = ['strategy', 'events_selected', 'event_precision', 'event_recall', 'onsets_selected',
                    'case_capture', 'boundary_tied_origins', 'smallest_quartile_slots']
    report = '\n\n'.join([
        '# Material-increase probability experiment',
        'Exploratory retrospective comparison on already-inspected outcomes. This fits a separate binary-event model; original point forecasts and prior results are preserved without correction. No prospective performance or operational confidence claim is supported.',
        '## Task and timing',
        'Predict whether next-month filings exceed the frozen available three-month reference by at least two cases AND two filings per 1,000 fixed 2021 renter households. This is an illustrative filing event, not a measure of household need. Train from January 2023; rolling validation July–December 2024; evaluation March 2025–September 2026, excluding missing January/April 2026 forecasts. Each evaluation method has 544 rows, 32 tracts, 17 origins and 73 events (13.42%).',
        'Only earlier origins with labels assumed available at the forecast date enter each expanding training set. All validation labels are available by February 1, 2025, before March evaluation. Current revised snapshots and assumed t+2 reporting dates prevent a true historical as-of claim.',
        '## Validation selection', table(vm.sort_values(['Brier', 'model'])),
        f'Selected baseline: **{baseline}**. Selected classifier: **{learned}**. Selection uses validation Brier only and is saved before evaluation. Logistic C values 0.01, 0.1 and 1 are tested on history and history-plus-structural groups. Both include renter exposure and the effective required case increase. Training-only scaling; no class balancing, resampling or probability calibration adjustment.',
        'The pooled baseline uses all available training event labels. The tract baseline shrinks each tract event frequency toward that pooled frequency with a fixed 20-observation weight. It uses only released training labels, not target-month outcomes.',
        '## Probability quality on the evaluation period', table(em),
        'Lower Brier and log loss are better; average precision and ROC AUC summarize ordering. Average precision depends on event frequency. A fitted probability is not automatically calibrated. Month-level, tract-level and size-group results are saved separately; repeated areas and months are dependent.',
        '### Fixed calibration bins for the selected classifier', table(calibration[calibration.model == learned].drop(columns='model')),
        'Bins are [low,high), with the last including 1. Empty bins contain no evidence. Observed frequencies in this inspected sample do not establish future calibration.',
        '## Same-capacity ranking comparison: top three', table(primary[display_cols]),
        'Capture means an event occurred in a selected tract; it does not mean services reached anyone. The pooled baseline is tied across all tracts at each origin, so its top-three membership is an ascending-GEOID bookkeeping comparison, not an informative geographic warning. Other boundary ties are recorded. Top-five results and an uncertain-denominator exclusion without refitting are included in the output; neither selects an evaluation winner.',
        '## Fixed 0.5 probability threshold', table(thresholds),
        'The 0.5 cutoff is illustrative, not a partner-approved cost threshold. No threshold is tuned on evaluation. Empty months are reported rather than forcing alerts.',
        '## Limits and next decision',
        'Compare probability quality and same-capacity event capture together before considering any further model. Neither a higher event capture nor a lower Brier score alone establishes useful intervention timing. Preserve separate sustained-burden and emerging-increase views. A prospective period, reliable reporting dates, more timely distress signals and agreed review costs are still needed before operational warnings. Alternate reporting-lag sensitivity is not tested in this experiment.',
        'Filings are cases, not unique households, completed evictions or homelessness. Fixed ACS exposure, denominator uncertainty, source coverage and unknown historical revisions remain. No causal explanation, service allocation or support recommendation is inferred.',
        '## Artifacts and preservation',
        'Specification: `event_probability_experiment_v1_spec.json`. Script: `scripts/run_event_probability_experiment_v1.py`. New results: `output/event_probability_experiment_v1/`. Exclusive creation and destination guards prevent overwriting. Source hashes and fit-availability audits are saved. No source refresh, deletion, deployment or external outreach.'
    ]) + '\n'
    with REPORT.open('x', encoding='utf-8') as f:
        f.write(report)
    print('SELECTED', baseline, learned)
    print(em.to_string(index=False))
    print(primary[display_cols].to_string(index=False))
    print(thresholds.to_string(index=False))

if __name__ == '__main__':
    main()
