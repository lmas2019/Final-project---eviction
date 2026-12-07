"""Read-only independent arithmetic, provenance, release-time and ranking checks."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/event_probability_experiment_v1'

def main():
    checks = json.loads((OUT / 'checks.json').read_text())
    spec = json.loads((ROOT / 'event_probability_experiment_v1_spec.json').read_text())
    selection = json.loads((OUT / 'selection.json').read_text())
    for name, digest in checks['input_sha256'].items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest
    panel = pd.read_csv(ROOT / 'output/model_panel/candidate_tract_month_panel.csv', dtype={'GEOID': str})
    panel = panel[panel.eligible_common_comparison].copy()
    mean_rate = panel[['filing_history_1', 'filing_history_2', 'filing_history_3']].mean(axis=1)
    assert np.allclose(mean_rate, panel.filing_history_mean_3)
    panel['event'] = ((panel.target_filings - mean_rate * panel.renter_households / 1000 >= 2 - 1e-9)
                      & (panel.target_rate_per1000_2021_renters - mean_rate >= 2 - 1e-9))
    audit = pd.read_csv(OUT / 'training_availability_audit.csv')
    for row in audit.itertuples(index=False):
        train = panel[(panel.target_month >= spec['training_start'])
                      & (panel.forecast_origin < row.forecast_origin)
                      & (panel.label_assumed_available_at <= row.forecast_origin)]
        assert len(train) == row.training_rows and train.event.sum() == row.training_events
        assert train.label_assumed_available_at.max() == row.latest_training_label_available
        assert train.target_month.max() == row.latest_training_target
        assert hashlib.sha256(train[['GEOID', 'target_month']].to_csv(index=False).encode()).hexdigest() == row.training_keys_sha256
    val = pd.read_csv(OUT / 'validation_predictions.csv', dtype={'GEOID': str})
    evaluation = pd.read_csv(OUT / 'evaluation_predictions.csv', dtype={'GEOID': str})
    keys = ['GEOID', 'target_month']
    assert pd.Timestamp(selection['validation_labels_available_at']) <= pd.Timestamp(spec['evaluation_start'] + '-01')
    vm = pd.read_csv(OUT / 'validation_metrics.csv')
    best_base = vm[vm.model.isin(spec['baselines'])].sort_values(['Brier', 'model']).iloc[0].model
    best_learned = vm[vm.model.str.startswith('logistic_')].sort_values(['Brier', 'model']).iloc[0].model
    assert (best_base, best_learned) == (selection['selected_baseline'], selection['selected_learned'])
    for predictions, metric_file in [(val, 'validation_metrics.csv'), (evaluation, 'evaluation_metrics.csv')]:
        saved_metrics = pd.read_csv(OUT / metric_file).set_index('model')
        assert not predictions.duplicated(keys + ['model']).any()
        match = predictions.merge(panel[keys + ['event']], on=keys, suffixes=('', '_source'), validate='many_to_one')
        assert (match.event == match.event_source).all()
        for name, g in predictions.groupby('model'):
            y = g.event.astype(int).to_numpy()
            p = g.probability.to_numpy()
            assert np.isfinite(p).all() and ((p > 0) & (p < 1)).all()
            assert np.isclose(np.mean((p - y)**2), saved_metrics.loc[name, 'Brier'])
            assert np.isclose(-np.mean(y * np.log(p) + (1 - y) * np.log(1 - p)), saved_metrics.loc[name, 'log_loss'])
            for month, z in g.groupby('target_month'):
                origin = z.forecast_origin.iloc[0]
                train = panel[(panel.target_month >= spec['training_start'])
                              & (panel.forecast_origin < origin) & (panel.label_assumed_available_at <= origin)]
                pooled = train.event.mean()
                if name == 'pooled_event_frequency':
                    assert np.allclose(z.probability, pooled)
                elif name == 'tract_shrunk_event_frequency':
                    for r in z.itertuples(index=False):
                        t = train[train.GEOID == r.GEOID]
                        assert np.isclose(r.probability, (t.event.sum() + 20 * pooled) / (len(t) + 20))
    values = pd.read_csv(ROOT / 'output/planning_rankings/comparison_values_1month.csv', dtype={'GEOID': str})
    expected_keys = set(map(tuple, values[keys].to_numpy()))
    for _, g in evaluation.groupby('model'):
        assert len(g) == 544 and g.event.sum() == 73 and set(map(tuple, g[keys].to_numpy())) == expected_keys
    ranking = pd.read_csv(OUT / 'ranking_summary.csv')
    selections = pd.read_csv(OUT / 'selected_tracts.csv', dtype={'GEOID': str})
    for r in ranking.itertuples(index=False):
        if r.strategy.startswith('original_'):
            score = r.strategy[len('original_'):]
            pool = values.copy()
        else:
            score = 'probability'
            pool = evaluation[evaluation.model == r.strategy].copy()
        if r.scenario != 'primary':
            pool = pool[~pool.flag_high_denominator_uncertainty]
        pieces = []
        for _, g in pool.groupby('target_month'):
            records = sorted(g.to_dict('records'), key=lambda x: (-x[score], x['GEOID']))
            pieces.extend(records[:r.capacity])
        chosen = pd.DataFrame(pieces)
        saved = selections[(selections.strategy == r.strategy) & (selections.capacity == r.capacity)
                           & (selections.ranking_scenario == r.scenario)]
        assert set(map(tuple, chosen[keys].to_numpy())) == set(map(tuple, saved[keys].to_numpy()))
        assert len(chosen) == r.slots and chosen.event.sum() == r.events_selected
        assert np.isclose(chosen.event.mean(), r.event_precision)
        assert np.isclose(chosen.event.sum() / pool.event.sum(), r.event_recall)
        assert chosen.onset.sum() == r.onsets_selected
        count_col = 'actual_count' if score != 'probability' else 'target_filings'
        assert np.isclose(chosen[count_col].sum() / pool[count_col].sum(), r.case_capture)
    cal = pd.read_csv(OUT / 'calibration_bins.csv')
    for r in cal.itertuples(index=False):
        g = evaluation[(evaluation.model == r.model) & (evaluation.probability >= r.bin_low)
                       & (evaluation.probability.le(r.bin_high) if r.bin_high == 1 else evaluation.probability.lt(r.bin_high))]
        assert len(g) == r.rows
        if len(g):
            assert np.isclose(g.probability.mean(), r.mean_probability)
            assert np.isclose(g.event.mean(), r.observed_event_rate)
    print(f'PASS: {len(audit)} fit-availability audits; validation-only selection; independent event labels, baseline probabilities, Brier/log loss, all {len(ranking)} shortlists and calibration bins; source hashes unchanged.')

if __name__ == '__main__':
    main()
