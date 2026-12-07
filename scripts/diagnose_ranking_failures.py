"""Create-only exploratory diagnostics of saved monthly shortlist failures."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/ranking_failure_diagnostic_v1'
REPORT = ROOT / 'RANKING_FAILURE_DIAGNOSTIC_V1.md'
INPUTS = ['ranking_failure_diagnostic_spec.json',
          'output/planning_rankings/comparison_values_1month.csv',
          'output/planning_rankings/selected_tracts.csv',
          'output/model_panel/candidate_tract_month_panel.csv',
          'output/panel_experiment_v2/evaluation_predictions.csv']

def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()

def table(frame):
    cols = list(frame.columns)
    lines = ['| ' + ' | '.join(cols) + ' |', '| ' + ' | '.join(['---'] * len(cols)) + ' |']
    for row in frame.itertuples(index=False, name=None):
        lines.append('| ' + ' | '.join(f'{x:.3f}' if isinstance(x, float) else str(x) for x in row) + ' |')
    return '\n'.join(lines)

def main():
    if OUT.exists() or REPORT.exists():
        raise SystemExit('Destination exists; refusing to overwrite. Choose a new version.')
    hashes = {p: digest(p) for p in INPUTS}
    a = pd.read_csv(ROOT / INPUTS[1], dtype={'GEOID': str, 'tract_label': str})
    panel = pd.read_csv(ROOT / INPUTS[3], dtype={'GEOID': str})
    assert len(a) == 544 and not a.duplicated(['GEOID', 'target_month']).any()
    a['required_increase_cases'] = np.maximum(2, 2 * a.renter_households / 1000)
    a['predicted_fraction_of_required_increase'] = a.regression_increase_count / a.required_increase_cases
    dc, dr = a.observed_increase_count, a.observed_increase_rate
    a['outcome_category'] = np.select(
        [a.event, dc.le(1e-9), dc.lt(2 - 1e-9) & dr.lt(2 - 1e-9), dc.lt(2 - 1e-9)],
        ['material_event', 'no_increase', 'positive_below_both', 'count_threshold_only_failed'],
        default='rate_threshold_only_failed')
    scores = ['regression_increase_rate', 'regression_increase_count',
              'baseline_increase_rate', 'baseline_increase_count', 'regression_count']
    for score in scores:
        ranks = a.sort_values(['target_month', score, 'GEOID'], ascending=[True, False, True])
        a.loc[ranks.index, score + '_rank'] = ranks.groupby('target_month').cumcount() + 1
        a[score + '_rank'] = a[score + '_rank'].astype(int)
    a['latest_assumed_available_month'] = (pd.PeriodIndex(a.target_month, freq='M') - 2).astype(str)
    latest = panel[['GEOID', 'target_month', 'target_filings']].rename(columns={
        'target_month': 'latest_assumed_available_month', 'target_filings': 'latest_available_cases'})
    a = a.merge(latest, on=['GEOID', 'latest_assumed_available_month'], how='left', validate='many_to_one')
    assert a.latest_available_cases.notna().all()
    selections = []
    summaries = []
    categories = []
    for score in scores:
        for k in [3, 5]:
            z = a[a[score + '_rank'].le(k)].copy()
            z['strategy'] = score
            z['capacity'] = k
            selections.append(z)
            summaries.append({'strategy': score, 'capacity': k, 'slots': len(z),
                'events': int(z.event.sum()), 'non_events': int((~z.event).sum()),
                'no_increase': int(z.outcome_category.eq('no_increase').sum()),
                'median_predicted_increase_cases': float(z.regression_increase_count.median()),
                'regression_predicted_material_events': int(z.predicted_event.sum()),
                'smallest_quartile_slots': int(z.size_group.eq('Q1_smallest').sum())})
            for category, g in z.groupby('outcome_category'):
                categories.append({'strategy': score, 'capacity': k, 'category': category, 'slots': len(g)})
    selected = pd.concat(selections, ignore_index=True)
    summary = pd.DataFrame(summaries)
    focus = a[a.regression_increase_rate_rank.le(3)].copy()
    frequency = focus.groupby(['GEOID', 'tract_label', 'renter_households', 'size_group'], as_index=False).agg(
        selected_origins=('target_month', 'size'), events=('event', 'sum'),
        predicted_increase_cases_median=('regression_increase_count', 'median'),
        actual_increase_cases_median=('observed_increase_count', 'median'))
    frequency['non_event_slots'] = frequency.selected_origins - frequency.events
    frequency = frequency.sort_values(['selected_origins', 'GEOID'], ascending=[False, True])
    misses = a[a.onset & a.regression_increase_rate_rank.gt(3)].copy()
    cases = a[a.tract_label.isin(['1421.00', '1413.01'])].sort_values(['GEOID', 'target_month'])
    overlap = []
    for month, g in a.groupby('target_month'):
        r = set(g.loc[g.regression_increase_rate_rank.le(3), 'GEOID'])
        b = set(g.loc[g.baseline_increase_rate_rank.le(3), 'GEOID'])
        overlap.append({'target_month': month, 'shared_slots': len(r & b),
            'regression_only_events': int(g[g.GEOID.isin(r - b)].event.sum()),
            'baseline_only_events': int(g[g.GEOID.isin(b - r)].event.sum())})
    # Reconstruct each original selection to catch ranking/tie policy divergence.
    original = pd.read_csv(ROOT / INPUTS[2], dtype={'GEOID': str})
    for score in scores:
        for k in [3, 5]:
            old = original[(original.horizon_months == 1) & (original.scenario == 'primary')
                           & (original.capacity == k) & (original.strategy == score)]
            new = a[a[score + '_rank'].le(k)]
            assert set(zip(old.GEOID, old.target_month)) == set(zip(new.GEOID, new.target_month))
    assert np.allclose(a.regression_count - a.historical_count, a.regression_increase_count)
    assert (a.event == a.observed_increase_count.ge(a.required_increase_cases - 1e-9)).all()
    assert len(misses) == 50 and int(a.event.sum()) == 73
    assert all(digest(p) == h for p, h in hashes.items())
    OUT.mkdir()  # Intentionally refuses existing output directories.
    outputs = {'all_monthly_diagnostics.csv': a, 'shortlist_diagnostics.csv': selected,
               'strategy_summary.csv': summary, 'selection_outcome_categories.csv': pd.DataFrame(categories),
               'rate_increase_top3_repetition.csv': frequency, 'missed_onsets.csv': misses,
               'focus_tract_timelines.csv': cases, 'baseline_overlap.csv': pd.DataFrame(overlap)}
    for name, frame in outputs.items():
        with (OUT / name).open('x', newline='', encoding='utf-8') as f:
            frame.to_csv(f, index=False)
    focus_cats = focus.outcome_category.value_counts().rename_axis('category').reset_index(name='slots')
    timeline = cases[(cases.tract_label == '1413.01') & cases.target_month.between('2026-05', '2026-07')]
    cols = ['target_month', 'actual_count', 'historical_count', 'regression_count',
            'latest_assumed_available_month', 'latest_available_cases', 'regression_increase_rate_rank',
            'regression_increase_count_rank', 'baseline_increase_rate_rank']
    text = '\n\n'.join([
        '# Monthly ranking failure diagnostic',
        'Exploratory analysis of already-inspected outcomes. Saved uncorrected forecasts, models and original outputs are preserved. No new model, correction or alert rule was fitted.',
        '## Repeated small changes versus material increases',
        '544 tract-months, 32 tracts and 17 evaluated origins. Events retain the existing two-case AND two-per-1,000 threshold against the frozen available three-month mean. Missing January/April 2026 forecasts remain absent. A non-event selection is relative to this illustrative definition; it does not establish absence of need.',
        table(summary),
        'The predicted-increase column always describes the regression, including rows selected by another strategy. Shortlist capacity is illustrative; no threshold or capacity is chosen using these outcomes.',
        '### Outcomes in the regression rate-increase top three', table(focus_cats),
        f'Across these 51 slots, the median predicted increase is {focus.regression_increase_count.median():.3f} cases. Only {int(focus.predicted_event.sum())} predictions clear both material thresholds. Ranking a small positive change highly is different from forecasting a material increase.',
        '### Repeated selections (all selected tracts)', table(frequency.drop(columns=['GEOID'])),
        'With fixed renter exposure R, a rate change equals the predicted case change times 1,000/R. A given case change therefore has a larger rate in a smaller tract. The material event, however, requires a case increase of at least max(2, 2R/1000). This arithmetic helps explain why highly ranked rate changes can still fall short of a material count change; it does not prove what causes model errors.',
        '## Previously identified sustained miss: tract 1413.01', table(timeline[cols]),
        'The latest-available column uses the inherited t-2 reporting assumption, not a verified historical release. Compare that column with the frozen reference and target outcomes to separate absent recent information from underpredicted magnitude after information becomes available. These retrospective comparisons do not identify causes or prove that faster data would fix forecasts.',
        f'Of 58 known evaluated event onsets, {len(misses)} are outside the regression rate-increase top three. Every missed onset and both focus tracts\' full evaluated timelines are saved in the new output folder; these two previously identified examples are not representative independent samples.',
        '## Baseline comparison', table(pd.DataFrame(overlap)),
        'Shared slots measure agreement, while exclusive event totals explain the difference between regression and baseline capture. Agreement and small net differences do not establish forecast superiority.',
        '## Next analysis decision',
        'Keep burden and increase views separate, and display expected case changes beside rate changes and the reference. The present shortlists do not support reliable surge warnings. A later event-probability experiment needs a new specification, chronological validation, calibration checks and explicit review costs; this inspected period cannot be relabeled as an untouched test. More timely distress inputs remain an acquisition question, not data to invent.',
        'Filings are cases, not unique households, completed evictions or homelessness. Fixed ACS denominators, uncertain boundaries, source coverage, assumed reporting lags and revised snapshots remain limitations. No service-need inference or intervention recommendation is supported.',
        '## Reproduction and preservation',
        'Run `.venv/Scripts/python.exe scripts/diagnose_ranking_failures.py` once with an unused destination. The script refuses existing destinations, opens new artifacts in exclusive-create mode, checks original shortlist membership and records source hashes. Results: `output/ranking_failure_diagnostic_v1/`.'
    ]) + '\n'
    with REPORT.open('x', encoding='utf-8') as f:
        f.write(text)
    checks = {'input_sha256': hashes, 'unchanged_inputs': all(digest(p) == h for p, h in hashes.items()),
              'rows': len(a), 'material_events': int(a.event.sum()), 'missed_onsets_top3': len(misses),
              'output_sha256': {name: hashlib.sha256((OUT / name).read_bytes()).hexdigest() for name in outputs},
              'original_shortlists_reconstructed': True, 'create_only': True}
    assert checks['unchanged_inputs']
    with (OUT / 'checks.json').open('x', encoding='utf-8') as f:
        json.dump(checks, f, indent=2)
    print(summary.to_string(index=False))
    print(focus_cats.to_string(index=False))
    print(timeline[cols].to_string(index=False))
    print('Created', REPORT.name, 'and', OUT.relative_to(ROOT))

if __name__ == '__main__':
    main()
