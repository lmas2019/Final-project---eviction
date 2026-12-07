"""Locked single-seed, matched-key walk-forward MARTIAN/benchmark evaluation.

Repeated seeds and branch/spatial ablations belong to step 5. Jobs checkpoint
individually so an interrupted evaluation can resume without silently refitting.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import warnings

os.environ.setdefault('OMP_NUM_THREADS', '2')
os.environ.setdefault('OPENBLAS_NUM_THREADS', '2')
from martian_network import ROOT, configure, build_model, load_fold, tf, keras
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
import sklearn
import joblib
from threadpoolctl import threadpool_limits

OUT = ROOT/'output/martian_step4_v1'
MODELS = ['latest', 'trailing3', 'trailing6', 'seasonal', 'ridge',
          'random_forest', 'hist_gradient_boosting', 'flat_MLP', 'single_LSTM', 'MARTIAN']
SEED = 1710


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def emit(message):
    print(time.strftime('%H:%M:%S')+' '+message, flush=True)
    with (OUT/'progress.log').open('a', encoding='utf-8') as handle:
        handle.write(time.strftime('%H:%M:%S')+' '+message+'\n')


def neural_inputs(batch, name):
    x = batch['scaled_x']
    if name == 'MARTIAN':
        return x
    if name == 'flat_MLP':
        return np.concatenate([a.reshape(len(a), -1) for a in x], axis=1)
    return np.concatenate([x[0], x[1], np.repeat(x[2][:, None, :], 6, axis=1)], axis=2)


def build_neural(name, labor_features):
    if name == 'MARTIAN':
        return build_model(labor_features)
    if name == 'flat_MLP':
        inputs = keras.Input((6+6*labor_features+8,))
        x = keras.layers.Dense(32, activation='relu')(inputs)
        x = keras.layers.Dense(16, activation='relu')(x)
    else:
        inputs = keras.Input((6, 1+labor_features+8))
        x = keras.layers.LSTM(16)(inputs)
        x = keras.layers.Dense(8, activation='relu')(x)
    model = keras.Model(inputs, keras.layers.Dense(1, activation='sigmoid')(x))
    model.compile(optimizer=keras.optimizers.Adam(learning_rate=0.0002,
        beta_1=0.9, beta_2=0.999, epsilon=1e-7), loss='mse')
    return model


class Progress(keras.callbacks.Callback):
    def __init__(self, job):
        super().__init__()
        self.job = job

    def on_epoch_end(self, epoch, logs=None):
        if epoch == 0 or (epoch+1) % 25 == 0:
            emit(f'{self.job}: epoch {epoch+1}, val_loss={logs["val_loss"]:.6f}')


def flatten(batch):
    return np.concatenate([x.reshape(len(x), -1) for x in batch['scaled_x']], axis=1)


def fit_predict(name, batches, target, directory, job):
    training, validation, test = [batches[k] for k in ['train', 'validation', 'test']]
    info = {}
    if name in ['latest', 'trailing3', 'trailing6']:
        width = {'latest': 1, 'trailing3': 3, 'trailing6': 6}[name]
        return test['x'][0][:, -width:, 0].mean(axis=1), info
    if name == 'seasonal':
        filings = pd.read_csv(ROOT/'output/county_replication_audit/county_198landtracts_filings_2020jan_2026sep.csv', dtype={'GEOID': str})
        filings['period'] = pd.PeriodIndex(pd.to_datetime(filings.month), freq='M')
        lookup = filings.set_index(['GEOID', 'period']).filings_2020
        result = []
        for row in test['keys'].itertuples():
            month = pd.Period(row.target_month, freq='M')-12
            assert month <= pd.Period(row.latest_filing_month, freq='M')
            result.append(lookup.loc[(row.GEOID, month)])
        return np.asarray(result, dtype=float), info
    if name in ['ridge', 'random_forest', 'hist_gradient_boosting']:
        train_x, val_x, test_x = [flatten(b) for b in [training, validation, test]]
        y = training['scaled_y'].ravel()
        if name == 'ridge':
            candidates = []
            for alpha in [0.1, 1, 10, 100]:
                estimator = Ridge(alpha=alpha).fit(train_x, y)
                prediction = target.inverse(estimator.predict(val_x).reshape(-1, 1)).ravel()
                score = float(np.mean((prediction-validation['y'].ravel())**2))
                candidates.append((score, alpha, estimator))
            score, alpha, estimator = min(candidates, key=lambda x: (x[0], x[1]))
            info = {'selected_alpha': alpha, 'validation_rmse': float(np.sqrt(score))}
        elif name == 'random_forest':
            estimator = RandomForestRegressor(n_estimators=100, max_depth=8,
                min_samples_leaf=8, max_features=1.0, random_state=SEED, n_jobs=2).fit(train_x, y)
        else:
            estimator = HistGradientBoostingRegressor(max_iter=100, max_depth=3,
                learning_rate=0.05, l2_regularization=10, early_stopping=False,
                random_state=SEED).fit(train_x, y)
        joblib.dump(estimator, directory/'estimator.joblib')
        return target.inverse(estimator.predict(test_x).reshape(-1, 1)).ravel(), info
    keras.backend.clear_session()
    keras.utils.set_random_seed(SEED)
    model = build_neural(name, training['x'][1].shape[-1])
    callback = keras.callbacks.EarlyStopping(monitor='val_loss', patience=10,
        min_delta=0, mode='min', restore_best_weights=True)
    start = time.time()
    history = model.fit(neural_inputs(training, name), training['scaled_y'],
        validation_data=(neural_inputs(validation, name), validation['scaled_y']),
        epochs=200, batch_size=32, shuffle=True,
        callbacks=[callback, Progress(job)], verbose=0)
    losses = history.history
    assert all(np.isfinite(v).all() for v in losses.values())
    # Calling the model directly avoids tf.data prediction threads and preserves rows.
    prediction = model(neural_inputs(test, name), training=False).numpy()
    model.save(directory/'model.keras')
    (directory/'history.json').write_text(json.dumps(losses, indent=2))
    info = {'epochs': len(losses['loss']), 'best_epoch': int(np.argmin(losses['val_loss']))+1,
        'best_val_scaled_mse': float(min(losses['val_loss'])), 'parameters': model.count_params(),
        'training_seconds': round(time.time()-start, 2)}
    return target.inverse(prediction).ravel(), info


def run(args):
    OUT.mkdir(parents=True, exist_ok=True)
    configure(SEED)
    manifest = {'seed': SEED, 'scope': 'step4 single seed; repeats and ablations deferred to step5',
        'spec_sha256': digest(ROOT/'martian_architecture_v1_spec.json'),
        'network_sha256': digest(ROOT/'scripts/martian_network.py'),
        'runner_sha256': digest(Path(__file__)), 'models': MODELS,
        'tensorflow': tf.__version__, 'keras': keras.__version__, 'sklearn': sklearn.__version__,
        'python': platform.python_version(), 'ridge_negative_predictions': 'retain raw; count and report; no correction',
        'event_reference': 'available trailing3; actual/predicted increase >=2 cases AND >=2 per1000 fixed2021 renters',
        'priority': 'top3/top5 based on predicted count per1000 fixed2021 renter households; emerging score subtracts trailing3 rate',
        'ties': 'descending score, then ascending GEOID',
        'no_test_selection': True}
    destination = OUT/'run_manifest.json'
    if destination.exists():
        recorded = json.loads(destination.read_text())
        if recorded.get('runner_sha256') != manifest['runner_sha256']:
            # Reporting-only bugfix provenance preserves the original training manifest.
            fix = json.loads((OUT/'reporting_fix_provenance.json').read_text())
            assert manifest['runner_sha256'] == fix['patched_runner_sha256']
            assert recorded['runner_sha256'] == fix['training_runner_sha256']
            assert digest(OUT/'evaluation_runner_at_training.py') == recorded['runner_sha256']
            manifest['runner_sha256'] = recorded['runner_sha256']
        assert recorded == manifest, 'Run manifest changed; use a new versioned output directory'
    else:
        destination.write_text(json.dumps(manifest, indent=2))
    plans = pd.read_csv(ROOT/'output/martian_architecture_v1/walk_forward_fold_plan.csv')
    (OUT/'planned_folds.csv').write_text(plans.to_csv(index=False))
    for row in plans.itertuples():
        if args.sensitivity and row.sensitivity != args.sensitivity:
            continue
        if row.test_rows == 0:
            emit(f'SKIP empty {row.sensitivity}/gap{row.paper_gap_months}/{row.fold_id}')
            continue
        names = args.models or MODELS
        stem = f'{row.sensitivity}/gap{row.paper_gap_months}/{row.fold_id}'
        if all((OUT/'jobs'/stem/name/'complete.json').exists() for name in names):
            continue
        emit('LOAD '+stem)
        batches, scalers, target = load_fold(row.fold_id, row.paper_gap_months, row.sensitivity)
        for name in names:
            directory = OUT/'jobs'/stem/name
            if (directory/'complete.json').exists():
                continue
            directory.mkdir(parents=True, exist_ok=True)
            job = stem+'/'+name
            emit('START '+job)
            start = time.time()
            with threadpool_limits(limits=2):
                prediction, info = fit_predict(name, batches, target, directory, job)
            assert len(prediction) == row.test_rows and np.isfinite(prediction).all()
            output = batches['test']['keys'].copy()
            output['fold_id'] = row.fold_id
            output['model'] = name
            output['seed'] = SEED
            output['actual'] = batches['test']['y'].ravel()
            output['predicted'] = prediction
            output['reference_trailing3'] = batches['test']['x'][0][:, -3:, 0].mean(axis=1)
            output['target_train_max'] = float(target.maximum[0])
            output['target_train_min'] = float(target.minimum[0])
            output.to_csv(directory/'predictions.csv', index=False)
            info.update({'job': job, 'rows': len(output), 'seed': SEED,
                'negative_predictions': int((prediction < 0).sum()),
                'test_actual_above_train_max': int((output.actual > target.maximum[0]).sum()),
                'seconds': round(time.time()-start, 2)})
            (directory/'scalers.json').write_text(json.dumps({'inputs': [s.state() for s in scalers], 'target': target.state()}, indent=2))
            (directory/'complete.json').write_text(json.dumps(info, indent=2))
            emit('DONE '+job+' '+json.dumps(info))
    freeze = subprocess.check_output([sys.executable, '-m', 'pip', 'freeze'], text=True)
    (ROOT/'requirements-martian-lock.txt').write_text(freeze)
    summarize()


def correlation(a, b):
    if len(a)<2 or np.std(a)==0 or np.std(b)==0:
        return float('nan')
    return float(spearmanr(a, b).statistic)


def basic(frame):
    error = frame.predicted-frame.actual
    valid = frame.renter_households > 0
    return {'rows': len(frame), 'origins': frame.origin.nunique(),
        'rmse': float(np.sqrt(np.mean(error**2))), 'mae': float(np.mean(abs(error))),
        'bias_predicted_minus_actual': float(error.mean()),
        'spearman': correlation(frame.actual, frame.predicted),
        'rate_mae_per1000': float(np.mean(abs(error[valid])*1000/frame.loc[valid, 'renter_households'])),
        'rate_rows': int(valid.sum()), 'negative_predictions': int((frame.predicted<0).sum()),
        'actual_above_training_max': int((frame.actual>frame.target_train_max).sum())}


def summarize():
    files = sorted((OUT/'jobs').glob('*/*/*/*/predictions.csv'))
    if not files:
        return
    data = pd.concat([pd.read_csv(p, dtype={'GEOID': str}) for p in files], ignore_index=True)
    denominators = pd.read_csv(ROOT/'output/county_replication_audit/county_198tracts_eight_acs_counts_2021.csv', dtype={'GEOID': str})[['GEOID','renter_households']]
    metros = pd.read_csv(ROOT/'output/county_replication_audit/county_tract_to_labor_area.csv', dtype={'GEOID': str})[['GEOID','labor_area']]
    data = data.merge(denominators, on='GEOID', validate='many_to_one').merge(metros, on='GEOID', validate='many_to_one')
    key = ['sensitivity','paper_gap_months','model','seed','origin','GEOID']
    assert not data.duplicated(key).any()
    data.to_csv(OUT/'all_predictions.csv', index=False)
    group = ['sensitivity','paper_gap_months','model']
    fold = []
    origin = []
    planning = []
    for keys, frame in data.groupby(group+['fold_id']):
        fold.append(dict(zip(group+['fold_id'], keys))|basic(frame))
    for keys, frame in data.groupby(group+['origin']):
        entry = dict(zip(group+['origin'], keys))
        origin.append(entry|basic(frame))
        rates = frame[frame.renter_households > 0].copy()
        rates['actual_rate'] = rates.actual*1000/rates.renter_households
        rates['predicted_rate'] = rates.predicted*1000/rates.renter_households
        rates['actual_increase'] = rates.actual-rates.reference_trailing3
        rates['predicted_increase'] = rates.predicted-rates.reference_trailing3
        rates['actual_increase_rate'] = rates.actual_increase*1000/rates.renter_households
        rates['predicted_increase_rate'] = rates.predicted_increase*1000/rates.renter_households
        actual_event = (rates.actual_increase>=2)&(rates.actual_increase_rate>=2)
        pred_event = (rates.predicted_increase>=2)&(rates.predicted_increase_rate>=2)
        tp = int((actual_event & pred_event).sum())
        record = entry|{'eligible_tracts':len(rates), 'actual_events':int(actual_event.sum()),
            'predicted_events':int(pred_event.sum()), 'true_positives':tp,
            'event_precision':tp/int(pred_event.sum()) if pred_event.sum() else np.nan,
            'event_recall':tp/int(actual_event.sum()) if actual_event.sum() else np.nan,
            'rate_spearman':correlation(rates.actual_rate,rates.predicted_rate)}
        for k in (3,5):
            def top(column):
                return set(rates.sort_values([column,'GEOID'],ascending=[False,True]).head(k).GEOID)
            level = top('predicted_rate')
            emerging = top('predicted_increase_rate')
            events = set(rates.loc[actual_event,'GEOID'])
            record[f'level_top{k}_overlap'] = len(level & top('actual_rate'))/k
            record[f'emerging_top{k}_overlap'] = len(emerging & top('actual_increase_rate'))/k
            record[f'emerging_top{k}_event_precision'] = len(emerging&events)/k
            record[f'emerging_top{k}_event_recall'] = len(emerging&events)/len(events) if events else np.nan
        planning.append(record)
    fold = pd.DataFrame(fold)
    origin = pd.DataFrame(origin)
    planning = pd.DataFrame(planning)
    fold.to_csv(OUT/'fold_metrics.csv',index=False)
    origin.to_csv(OUT/'origin_metrics.csv',index=False)
    planning.to_csv(OUT/'planning_metrics_by_origin.csv',index=False)
    summary = []
    for keys, frame in data.groupby(group):
        f = fold
        o = origin
        p = planning
        for column, value in zip(group,keys):
            f=f[f[column]==value]; o=o[o[column]==value]; p=p[p[column]==value]
        full = f[f.origins==3]
        summary.append(dict(zip(group,keys))|basic(frame)|{
            'nonempty_folds':len(f), 'author_mean_fold_rmse':float(f.rmse.mean()),
            'author_mean_fold_spearman':float(f.spearman.mean()),
            'mean_origin_spearman':float(o.spearman.mean()),
            'full_fold_only_mean_rmse':float(full.rmse.mean()) if len(full) else np.nan,
            'mean_rate_spearman':float(p.rate_spearman.mean()),
            'mean_level_top3_overlap':float(p.level_top3_overlap.mean()),
            'mean_emerging_top3_overlap':float(p.emerging_top3_overlap.mean()),
            'mean_emerging_top3_event_recall':float(p.emerging_top3_event_recall.mean()),
            'event_tp':int(p.true_positives.sum()), 'event_actual':int(p.actual_events.sum()),
            'event_predicted':int(p.predicted_events.sum())})
    summary=pd.DataFrame(summary).sort_values(['sensitivity','paper_gap_months','author_mean_fold_rmse'])
    summary.to_csv(OUT/'summary_metrics.csv',index=False)
    diagnostics=[]
    data['renter_size_band']=pd.cut(data.renter_households,[-1,250,500,1000,np.inf],labels=['<=250','251-500','501-1000','>1000']).astype(str)
    for dimension in ['labor_area','renter_size_band']:
        for keys, frame in data.groupby(group+[dimension]):
            diagnostics.append(dict(zip(group,keys[:-1]))|{'dimension':dimension,'value':keys[-1]}|basic(frame))
    pd.DataFrame(diagnostics).to_csv(OUT/'subgroup_metrics.csv',index=False)
    # Pair the sensitivity to the exact primary test keys before comparing coverage.
    primary_keys=data[(data.sensitivity=='full_11_labor')&(data.model=='MARTIAN')][['paper_gap_months','origin','GEOID']]
    paired=data[data.sensitivity=='employment_only_10'].merge(primary_keys,on=['paper_gap_months','origin','GEOID'],validate='many_to_one')
    matched=[]
    for keys,frame in paired.groupby(['paper_gap_months','model']):
        matched.append(dict(zip(['paper_gap_months','model'],keys))|basic(frame))
    pd.DataFrame(matched).to_csv(OUT/'employment_sensitivity_on_primary_keys.csv',index=False)
    # Descriptive paired-origin bootstrap, all tract rows retained per sampled month.
    bootstrap=[]
    for (sensitivity,gap), frame in data.groupby(['sensitivity','paper_gap_months']):
        reference=frame[frame.model=='MARTIAN']
        for name in MODELS:
            if name=='MARTIAN': continue
            comparison=frame[frame.model==name]
            if len(reference)!=len(comparison) or not len(reference): continue
            paired=reference.merge(comparison,on=['origin','GEOID'],suffixes=('_m','_b'),validate='one_to_one')
            months=sorted(paired.origin.unique())
            squared_m=[np.square(g.predicted_m-g.actual_m).to_numpy() for _,g in paired.groupby('origin')]
            squared_b=[np.square(g.predicted_b-g.actual_b).to_numpy() for _,g in paired.groupby('origin')]
            rng=np.random.default_rng(SEED)
            differences=[]
            for _ in range(1000):
                indexes=rng.integers(0,len(months),len(months))
                differences.append(np.sqrt(np.concatenate([squared_m[i] for i in indexes]).mean())-
                    np.sqrt(np.concatenate([squared_b[i] for i in indexes]).mean()))
            bootstrap.append({'sensitivity':sensitivity,'paper_gap_months':gap,'comparison':name,
                'rmse_difference_MARTIAN_minus_baseline':float(np.sqrt(np.concatenate(squared_m).mean())-np.sqrt(np.concatenate(squared_b).mean())),
                'descriptive_p025':float(np.quantile(differences,.025)), 'descriptive_p975':float(np.quantile(differences,.975)),
                'origins':len(months), 'limitation':'origin bootstrap descriptive only; temporal dependence and few months remain'})
    pd.DataFrame(bootstrap).to_csv(OUT/'paired_origin_bootstrap.csv',index=False)
    jobs=list((OUT/'jobs').glob('*/*/*/*/complete.json'))
    metadata=[json.loads(p.read_text()) for p in jobs]
    pd.DataFrame(metadata).to_csv(OUT/'training_registry.csv',index=False)
    expected=(pd.read_csv(OUT/'planned_folds.csv').test_rows>0).sum()*len(MODELS)
    validation={'completed_jobs':len(jobs),'expected_jobs':int(expected),
        'all_planned_nonempty_jobs_complete':bool(len(jobs)==expected),
        'prediction_rows':len(data),'unique_prediction_keys':True,
        'model_row_counts':summary[['sensitivity','paper_gap_months','model','rows']].to_dict('records')}
    for (sensitivity,gap),frame in data.groupby(['sensitivity','paper_gap_months']):
        sizes=frame.groupby('model').size()
        assert sizes.nunique()==1
        if len(sizes)==len(MODELS):
            assert frame.groupby(['origin','GEOID']).model.nunique().eq(len(MODELS)).all()
    (OUT/'evaluation_checks.json').write_text(json.dumps(validation,indent=2))
    emit(f'SUMMARY {len(jobs)}/{expected} jobs; {len(data)} prediction rows')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--sensitivity',choices=['full_11_labor','employment_only_10'])
    parser.add_argument('--models',nargs='+',choices=MODELS)
    parser.add_argument('--summarize-only',action='store_true')
    arguments=parser.parse_args()
    if arguments.summarize_only:
        summarize()
    else:
        run(arguments)
