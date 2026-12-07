"""Append-only local prospective registration, issuance, scoring and readiness."""
from pathlib import Path
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import argparse
import hashlib
import io
import json
import warnings
import numpy as np
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output/prospective_validation_v1'
SPEC = ROOT / 'prospective_validation_v1_spec.json'
NY = ZoneInfo('America/New_York')

def now():
    return datetime.now(timezone.utc)

def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()

def write_json(path, data):
    with path.open('x', encoding='utf-8') as f:
        json.dump(data, f, indent=2)

def write_csv(path, frame):
    with path.open('x', encoding='utf-8', newline='') as f:
        frame.to_csv(f, index=False)

def copy_new(path, content):
    with path.open('xb') as f:
        f.write(content)

def require(condition, message):
    if not condition:
        raise ValueError(message)

def register():
    require(not OUT.exists(), 'Registration already exists; refusing to replace it.')
    stamp = now()
    sources = ['prospective_validation_v1_spec.json', 'scripts/prospective_validation_v1.py',
               'output/model_panel/candidate_tract_month_panel.csv', 'output/model_panel/panel_manifest.json',
               'output/event_probability_experiment_v1/selection.json']
    content = {name: (ROOT / name).read_bytes() for name in sources}
    spec = json.loads(content[sources[0]])
    require(stamp.astimezone(NY).strftime('%Y-%m') < spec['target_months'][0], 'First target must still be in the future.')
    selection = json.loads(content[sources[4]])
    require(selection['selected_learned'] == 'logistic_history_structural_C1', 'Selected model differs from locked protocol.')
    p = pd.read_csv(ROOT / sources[2], dtype={'GEOID': str})
    p = p[p.eligible_common_comparison & p.target_month.ge('2023-01')
          & pd.to_datetime(p.label_assumed_available_at).le(pd.Timestamp(stamp.date()))].copy()
    p['required_increase_cases'] = np.maximum(2, 2 * p.renter_households / 1000)
    p['event'] = ((p.target_rate_per1000_2021_renters - p.filing_history_mean_3 >= 2 - 1e-9)
                  & (p.target_filings - p.filing_history_mean_3 * p.renter_households / 1000 >= 2 - 1e-9))
    features = json.loads(content[sources[3]])['features']['history_structural'] + ['renter_households', 'required_increase_cases']
    warnings.simplefilter('error', ConvergenceWarning)
    fit = make_pipeline(StandardScaler(), LogisticRegression(C=1, solver='lbfgs', max_iter=5000))
    fit.fit(p[features], p.event.astype(int))
    static_cols = ['GEOID', 'renter_households', 'severe_rent_burden_share', 'household_poverty_share',
                   'renters_in_5plusunit_buildings_share', 'flag_high_denominator_uncertainty']
    static = p[static_cols].drop_duplicates().sort_values('GEOID')
    require(len(static) == 32 and not static.GEOID.duplicated().any(), 'Expected fixed 32-tract universe.')
    pooled = float(p.event.mean())
    per_tract = p.groupby('GEOID').event.agg(['sum', 'count'])
    model = {'features': features, 'scaler_mean': fit[0].mean_.tolist(), 'scaler_scale': fit[0].scale_.tolist(),
             'coefficients': fit[1].coef_[0].tolist(), 'intercept': float(fit[1].intercept_[0]),
             'pooled_probability': pooled,
             'tract_probabilities': {g: float((r['sum'] + 20 * pooled) / (r['count'] + 20)) for g, r in per_tract.iterrows()}}
    # Verify portable JSON inference against fitted sklearn output before saving.
    linear = ((p[features].to_numpy() - fit[0].mean_) / fit[0].scale_) @ fit[1].coef_[0] + fit[1].intercept_[0]
    require(np.allclose(1 / (1 + np.exp(-linear)), fit.predict_proba(p[features])[:, 1]), 'Portable model mismatch.')
    require(all((ROOT / n).read_bytes() == b for n, b in content.items()), 'Source changed during registration.')
    OUT.mkdir()
    snapshots = OUT / 'registration_sources'
    snapshots.mkdir()
    archived = {}
    for i, (name, data) in enumerate(content.items()):
        filename = f'{i:02d}_{Path(name).name}'
        copy_new(snapshots / filename, data)
        archived[name] = {'archive': str(Path('registration_sources') / filename), 'sha256': sha_bytes(data)}
    write_json(OUT / 'protocol.json', spec)
    write_json(OUT / 'model.json', model)
    write_csv(OUT / 'registered_tract_context.csv', static)
    write_csv(OUT / 'training_rows.csv', p)
    write_csv(OUT / 'filings_input_template.csv', pd.DataFrame(columns=['GEOID', 'month', 'cases']))
    write_json(OUT / 'source_metadata_template.json', {'source_url': '', 'raw_sha256': '', 'normalized_sha256': '',
        'retrieved_at': '', 'available_at': '', 'complete_months': [], 'reviewed_complete': False,
        'completeness_evidence': '', 'publisher_updated_at': None})
    lock = {'registered_at_utc': stamp.isoformat(), 'registered_at_local': stamp.astimezone(NY).isoformat(),
            'training_rows': len(p), 'training_events': int(p.event.sum()), 'latest_training_target': p.target_month.max(),
            'latest_assumed_label_date': p.label_assumed_available_at.max(), 'source_inputs': archived,
            'artifact_sha256': {n: sha_bytes((OUT / n).read_bytes()) for n in
                ['protocol.json', 'model.json', 'registered_tract_context.csv', 'training_rows.csv']},
            'status': 'Registered only. No future forecast, outcome or scheduled job created.'}
    write_json(OUT / 'registration.json', lock)
    write_csv(OUT / 'planned_origins.csv', pd.DataFrame({'target_month': spec['target_months'],
        'status_at_registration': 'not_issued', 'latest_required_filing_month': [str(pd.Period(m, 'M') - 2) for m in spec['target_months']]}))
    print(json.dumps({k: v for k, v in lock.items() if k not in ['source_inputs', 'artifact_sha256']}, indent=2))

def locked():
    registration = json.loads((OUT / 'registration.json').read_text())
    for name, digest in registration['artifact_sha256'].items():
        require(sha_bytes((OUT / name).read_bytes()) == digest, f'Registered artifact changed: {name}')
    for info in registration['source_inputs'].values():
        require(sha_bytes((OUT / info['archive']).read_bytes()) == info['sha256'], 'Archived input changed.')
    for name in ['prospective_validation_v1_spec.json', 'scripts/prospective_validation_v1.py']:
        require(sha_bytes((ROOT / name).read_bytes()) == registration['source_inputs'][name]['sha256'], 'Registered protocol/tool changed; use a new experiment version.')
    return json.loads((OUT / 'protocol.json').read_text()), json.loads((OUT / 'model.json').read_text())

def read_snapshot(args, required_months, stamp):
    raw = Path(args.raw).read_bytes()
    normalized = Path(args.filings).read_bytes()
    metadata_bytes = Path(args.metadata).read_bytes()
    meta = json.loads(metadata_bytes)
    require(meta.get('raw_sha256') == sha_bytes(raw), 'Raw source hash mismatch.')
    require(meta.get('normalized_sha256') == sha_bytes(normalized), 'Normalized source hash mismatch.')
    require(meta.get('source_url', '').startswith(('https://', 'http://')), 'Source URL required.')
    require(meta.get('reviewed_complete') is True and bool(meta.get('completeness_evidence', '').strip()), 'Completeness review required.')
    times = []
    for field in ['available_at', 'retrieved_at']:
        t = datetime.fromisoformat(meta[field])
        require(t.tzinfo is not None and t <= stamp, f'Invalid or future {field}.')
        times.append(t)
    require(times[0] <= times[1], 'Availability cannot postdate retrieval.')
    require(set(required_months).issubset(meta['complete_months']), 'Required months not reviewed complete.')
    frame = pd.read_csv(io.BytesIO(normalized), dtype={'GEOID': str, 'month': str})
    require(set(frame.columns) == {'GEOID', 'month', 'cases'}, 'Use only GEOID, month, cases aggregate columns.')
    require(not frame.duplicated(['GEOID', 'month']).any(), 'Duplicate tract/month.')
    require(not frame.isna().any().any(), 'Missing source values.')
    require(np.isfinite(frame.cases).all() and (frame.cases >= 0).all() and np.allclose(frame.cases, np.round(frame.cases)), 'Invalid case counts.')
    ids = set(pd.read_csv(OUT / 'registered_tract_context.csv', dtype={'GEOID': str}).GEOID)
    for month in required_months:
        require(set(frame.loc[frame.month == month, 'GEOID']) == ids, f'Incomplete tract universe for {month}; no zero filling.')
    return frame, {'raw_source.bin': raw, 'normalized_filings.csv': normalized, 'source_metadata.json': metadata_bytes}

def archive_snapshot(destination, blobs):
    for name, data in blobs.items():
        copy_new(destination / name, data)
    return {name: sha_bytes(data) for name, data in blobs.items()}

def issue(args):
    spec, model = locked()
    stamp = now()
    target = pd.Period(args.target, 'M')
    require(str(target) in spec['target_months'], 'Target outside registered window.')
    require(str(pd.Period(stamp.astimezone(NY).strftime('%Y-%m'), 'M') + 1) == str(target), 'Issue only during preceding calendar month; backdating refused.')
    destination = OUT / ('forecast_' + str(target))
    require(not destination.exists(), 'Forecast already exists; no replacement.')
    needed = [str(target - k) for k in [2, 3, 4, 12]]
    counts, blobs = read_snapshot(args, needed, stamp)
    static = pd.read_csv(OUT / 'registered_tract_context.csv', dtype={'GEOID': str})
    lookup = counts.set_index(['GEOID', 'month']).cases
    rows = []
    for r in static.to_dict('records'):
        g = r['GEOID']; exposure = r['renter_households']
        history = [float(lookup.loc[(g, str(target - k))]) for k in [2, 3, 4]]
        r.update({'filing_history_1': history[0] * 1000 / exposure,
                  'filing_history_mean_3': np.mean(history) * 1000 / exposure,
                  'seasonal_naive_rate': lookup.loc[(g, str(target - 12))] * 1000 / exposure,
                  'month_sin': np.sin(2 * np.pi * target.month / 12), 'month_cos': np.cos(2 * np.pi * target.month / 12),
                  'required_increase_cases': max(2, 2 * exposure / 1000), 'reference_cases': float(np.mean(history)),
                  'target_month': str(target)})
        rows.append(r)
    f = pd.DataFrame(rows)
    standardized = (f[model['features']].to_numpy() - np.array(model['scaler_mean'])) / np.array(model['scaler_scale'])
    linear = standardized @ np.array(model['coefficients']) + model['intercept']
    f['logistic_probability'] = 1 / (1 + np.exp(-np.clip(linear, -700, 700)))
    f['pooled_probability'] = model['pooled_probability']
    f['tract_probability'] = f.GEOID.map(model['tract_probabilities'])
    require(np.isfinite(f[model['features'] + ['logistic_probability']]).all().all(), 'Nonfinite features/predictions.')
    destination.mkdir()
    sources = archive_snapshot(destination, blobs)
    write_csv(destination / 'predictions.csv', f)
    write_json(destination / 'issuance.json', {'issued_at_utc': stamp.isoformat(), 'issued_at_local': stamp.astimezone(NY).isoformat(),
        'target_month': str(target), 'required_observation_months': needed, 'source_sha256': sources,
        'predictions_sha256': sha_bytes((destination / 'predictions.csv').read_bytes()),
        'registration_sha256': sha_bytes((OUT / 'registration.json').read_bytes()),
        'completeness': 'Human-reviewed source declaration; software checked schema, timestamps, hashes and tract coverage.'})
    print('Issued research forecast:', destination)

def score(args):
    spec, model = locked()
    stamp = now()
    require(args.target in spec['target_months'], 'Target outside registered window.')
    require(args.target < stamp.astimezone(NY).strftime('%Y-%m'), 'Target month has not ended.')
    forecast = OUT / ('forecast_' + args.target)
    issuance = json.loads((forecast / 'issuance.json').read_text())
    require(sha_bytes((forecast / 'predictions.csv').read_bytes()) == issuance['predictions_sha256'], 'Forecast changed.')
    require(sha_bytes((OUT / 'registration.json').read_bytes()) == issuance['registration_sha256'], 'Registration changed.')
    for name, digest in issuance['source_sha256'].items():
        require(sha_bytes((forecast / name).read_bytes()) == digest, 'Forecast source snapshot changed.')
    require(datetime.fromisoformat(issuance['issued_at_utc']).astimezone(NY).strftime('%Y-%m') < args.target, 'Forecast was not prospective.')
    destination = OUT / ('score_' + args.target)
    require(not destination.exists(), 'First accepted score already exists; no replacement.')
    counts, blobs = read_snapshot(args, [args.target], stamp)
    f = pd.read_csv(forecast / 'predictions.csv', dtype={'GEOID': str})
    outcomes = counts[counts.month == args.target][['GEOID', 'cases']]
    f = f.merge(outcomes, on='GEOID', validate='one_to_one')
    f['event'] = (f.cases - f.reference_cases >= 2 - 1e-9) & ((f.cases - f.reference_cases) * 1000 / f.renter_households >= 2 - 1e-9)
    metrics = []; ranking = []; calibration = []
    for column in ['logistic_probability', 'pooled_probability', 'tract_probability']:
        y = f.event.astype(int).to_numpy(); p = f[column].to_numpy(); clipped = np.clip(p, 1e-15, 1 - 1e-15)
        metrics.append({'model': column, 'rows': len(f), 'events': int(y.sum()), 'Brier': float(np.mean((p - y)**2)),
            'log_loss': float(-np.mean(y * np.log(clipped) + (1 - y) * np.log(1 - clipped))),
            'event_rate': float(y.mean()), 'mean_probability': float(p.mean())})
        ordered = f.sort_values([column, 'GEOID'], ascending=[False, True])
        for k in [3, 5]:
            z = ordered.head(k)
            ranking.append({'model': column, 'capacity': k, 'selected': len(z), 'events_selected': int(z.event.sum()),
                'events_total': int(f.event.sum()), 'precision': float(z.event.mean()),
                'recall': float(z.event.sum() / f.event.sum()) if f.event.sum() else None,
                'case_capture': float(z.cases.sum() / f.cases.sum()) if f.cases.sum() else None,
                'boundary_tie': bool(abs(ordered.iloc[k][column] - ordered.iloc[k - 1][column]) <= 1e-9)})
        edges = [0, .1, .2, .3, .5, 1]
        for lo, hi in zip(edges[:-1], edges[1:]):
            z = f[(f[column] >= lo) & (f[column].le(hi) if hi == 1 else f[column].lt(hi))]
            calibration.append({'model': column, 'bin_low': lo, 'bin_high': hi, 'rows': len(z),
                'mean_probability': float(z[column].mean()) if len(z) else None,
                'event_rate': float(z.event.mean()) if len(z) else None})
    destination.mkdir()
    hashes = archive_snapshot(destination, blobs)
    write_csv(destination / 'scored_rows.csv', f)
    write_csv(destination / 'metrics.csv', pd.DataFrame(metrics))
    write_csv(destination / 'ranking_metrics.csv', pd.DataFrame(ranking))
    write_csv(destination / 'calibration_bins.csv', pd.DataFrame(calibration))
    write_json(destination / 'scoring.json', {'scored_at_utc': stamp.isoformat(), 'target_month': args.target,
        'source_sha256': hashes, 'forecast_sha256': issuance['predictions_sha256'],
        'status': 'First reviewed-complete outcome snapshot; no revisions silently substituted.'})
    print(pd.DataFrame(metrics).to_string(index=False))

def status():
    spec, _ = locked()
    for month in spec['target_months']:
        issued = (OUT / ('forecast_' + month) / 'issuance.json').is_file()
        scored = (OUT / ('score_' + month) / 'scoring.json').is_file()
        print(month, 'scored' if scored else 'issued; awaiting complete outcome' if issued else 'not issued',
              '| latest required filing month:', pd.Period(month, 'M') - 2)
    print('No scheduler is installed. Missing forecasts are not backfilled or counted as zero.')

def review():
    spec, _ = locked()
    frames = []
    missing = []
    for month in spec['target_months']:
        path = OUT / ('score_' + month) / 'scored_rows.csv'
        if not path.is_file():
            missing.append(month)
        else:
            f = pd.read_csv(path, dtype={'GEOID': str})
            require(len(f) == 32 and f.target_month.eq(month).all(), 'Invalid scored universe.')
            frames.append(f)
    print('Unscored target months:', ', '.join(missing) if missing else 'none')
    if not frames:
        print('No prospective outcomes scored yet; no performance claim is available.')
        return
    all_rows = pd.concat(frames, ignore_index=True)
    y = all_rows.event.astype(int).to_numpy()
    print('Final descriptive review' if not missing else 'Incomplete descriptive monitoring; no early model selection')
    for column in ['logistic_probability', 'pooled_probability', 'tract_probability']:
        p = all_rows[column].to_numpy()
        print(column, 'rows=', len(p), 'events=', int(y.sum()), 'Brier=', float(np.mean((p - y)**2)))
    delta = (all_rows.logistic_probability - y)**2 - (all_rows.pooled_probability - y)**2
    print('Paired Brier difference, classifier minus pooled:', float(delta.mean()))
    print('Small dependent sample; no superiority or intervention-effect claim.')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['register', 'status', 'issue', 'score', 'review'])
    parser.add_argument('--target')
    parser.add_argument('--filings')
    parser.add_argument('--raw')
    parser.add_argument('--metadata')
    args = parser.parse_args()
    if args.action in ['issue', 'score']:
        require(all([args.target, args.filings, args.raw, args.metadata]), 'target, filings, raw and metadata are required.')
    {'register': register, 'status': status, 'review': review, 'issue': lambda: issue(args), 'score': lambda: score(args)}[args.action]()

if __name__ == '__main__':
    main()
