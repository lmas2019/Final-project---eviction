"""Author-compatible MARTIAN network and release-aware fold preparation.

The author's missing myutils is reconstructed according to the versioned spec.
No held-out labels are used to fit preprocessing or weights.
"""
from pathlib import Path
import json
import os

os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '2')
os.environ.setdefault('TF_ENABLE_ONEDNN_OPTS', '0')
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow import keras

ROOT = Path(__file__).resolve().parents[1]


def configure(seed=1710):
    tf.config.threading.set_inter_op_parallelism_threads(2)
    tf.config.threading.set_intra_op_parallelism_threads(2)
    keras.utils.set_random_seed(seed)
    tf.config.experimental.enable_op_determinism()


def build_model(labor_features=11):
    if labor_features not in (10, 11):
        raise ValueError('Expected eleven primary or ten sensitivity labor features')
    # Creation order and layer settings follow the archived author function.
    acs = keras.Input((8,), name='acs')
    a = keras.layers.Dense(16, activation='relu', name='acs_dense16')(acs)
    a = keras.layers.Dense(8, activation='relu', name='acs_dense8')(a)
    a = keras.layers.Dense(1, activation='sigmoid', name='acs_representation')(a)
    labor = keras.Input((6, labor_features), name='labor')
    l = keras.layers.LSTM(16, name='labor_lstm')(labor)
    l = keras.layers.Dense(8, activation='relu', name='labor_dense8')(l)
    l = keras.layers.Dense(1, activation='sigmoid', name='labor_representation')(l)
    filings = keras.Input((6, 1), name='filings')
    f = keras.layers.LSTM(16, name='filing_lstm')(filings)
    f = keras.layers.Dense(8, activation='relu', name='filing_dense8')(f)
    f = keras.layers.Dense(4, activation='relu', name='filing_representation')(f)
    fused = keras.layers.Concatenate(name='fusion')([f, l, a])
    output = keras.layers.Dense(1, activation='sigmoid', name='prediction')(fused)
    model = keras.Model([filings, labor, acs], output, name='MARTIAN')
    model.compile(optimizer=keras.optimizers.Adam(learning_rate=0.0002,
        beta_1=0.9, beta_2=0.999, epsilon=1e-7), loss='mse')
    return model


class MinMax:
    """Training-only feature scaling; time positions share each feature's range."""
    def fit(self, x):
        flat = np.asarray(x, dtype=np.float32).reshape(-1, x.shape[-1])
        if not np.isfinite(flat).all():
            raise ValueError('Missing/non-finite training inputs')
        self.minimum = flat.min(axis=0)
        self.maximum = flat.max(axis=0)
        self.scale = np.where(self.maximum > self.minimum,
                              self.maximum-self.minimum, 1).astype('float32')
        return self

    def transform(self, x):
        return ((np.asarray(x, dtype=np.float32)-self.minimum)/self.scale).astype('float32')

    def inverse(self, x):
        return np.asarray(x)*self.scale+self.minimum

    def state(self):
        return {k: getattr(self, k).tolist() for k in ('minimum', 'maximum', 'scale')}


def load_fold(fold_id='2025-05', gap=1, sensitivity='full_11_labor'):
    spec = json.loads((ROOT/'martian_architecture_v1_spec.json').read_text())
    out = ROOT/'output/martian_architecture_v1'
    plans = pd.read_csv(out/'walk_forward_fold_plan.csv')
    selected = plans[(plans.fold_id == fold_id) & (plans.paper_gap_months == gap)
                     & (plans.sensitivity == sensitivity)]
    if gap not in (1, 2, 3):
        raise ValueError('Paper gap must be one, two or three')
    if len(selected) != 1:
        raise ValueError('Fold selection must match exactly one registry record')
    plan = selected.iloc[0]
    available = pd.read_csv(out/'sample_availability.csv', dtype={'GEOID': str})
    rows = available[(available.sensitivity == sensitivity) &
        (available.paper_gap_months == gap) & available.inputs_complete & available.outcome_present].copy()
    known = rows[(rows.origin < fold_id) &
        (pd.to_datetime(rows.label_assumed_available_at) <= pd.Timestamp(plan.fit_date))]
    val_origins = plan.validation_origins.split(',')
    split = {'train': known[~known.origin.isin(val_origins)],
             'validation': known[known.origin.isin(val_origins)],
             'test': rows[rows.origin.isin(str(plan.planned_test_origins).split(','))]}
    for name, expected in [('train', 'training_rows'), ('validation', 'validation_rows'), ('test', 'test_rows')]:
        assert len(split[name]) == int(plan[expected])
    assert set(split['train'].origin).isdisjoint(split['validation'].origin)
    assert (pd.to_datetime(known.label_assumed_available_at) <= pd.Timestamp(plan.fit_date)).all()
    counts = pd.read_csv(ROOT/'output/county_replication_audit/county_198landtracts_filings_2020jan_2026sep.csv', dtype={'GEOID': str})
    counts['period'] = pd.PeriodIndex(pd.to_datetime(counts.month), freq='M')
    lookup = counts.set_index(['GEOID', 'period']).filings_2020
    registry = pd.read_csv(ROOT/'output/county_replication_audit/county_tract_to_labor_area.csv', dtype={'GEOID': str, 'labor_area_code': str}).set_index('GEOID')
    labor_columns = spec['features']['labor_order']
    if sensitivity == 'employment_only_10':
        labor_columns = [c for c in labor_columns if c != 'metro_unemployment_rate']
    elif sensitivity != 'full_11_labor':
        raise ValueError('Unknown sensitivity')
    labor = {}
    for area, path in [('35300', 'output/martian_inputs/bls_metro_labor_monthly_wide.csv'),
                       ('47930', 'output/county_replication_audit/waterbury_shelton_labor_monthly_wide.csv')]:
        df = pd.read_csv(ROOT/path)
        df.index = pd.PeriodIndex(df.month, freq='M')
        labor[area] = df
    acs = {year: pd.read_csv(out/f'code_feature_derivatives_acs{year}.csv', dtype={'GEOID': str}).set_index('GEOID') for year in (2021, 2024)}
    batches = {}
    for name, frame in split.items():
        frame = frame.sort_values(['origin', 'GEOID']).reset_index(drop=True)
        f, l, a, y = [], [], [], []
        for row in frame.itertuples():
            origin = pd.Period(row.origin, freq='M')
            year = 2024 if origin.to_timestamp() >= pd.Timestamp('2026-01-29') else 2021
            f.append([[lookup.loc[(row.GEOID, origin-i)]] for i in range(7, 1, -1)])
            l.append(labor[registry.loc[row.GEOID, 'labor_area_code']].loc[
                [origin-i for i in range(8, 2, -1)], labor_columns].to_numpy())
            a.append(acs[year].loc[row.GEOID, spec['features']['acs_order']].to_numpy())
            y.append([lookup.loc[(row.GEOID, pd.Period(row.target_month, freq='M'))]])
        n = len(frame)
        batches[name] = {'keys': frame, 'x': [np.asarray(f, dtype='float32').reshape(n, 6, 1),
            np.asarray(l, dtype='float32').reshape(n, 6, len(labor_columns)),
            np.asarray(a, dtype='float32').reshape(n, 8)],
            'y': np.asarray(y, dtype='float32').reshape(n, 1)}
        assert all(np.isfinite(x).all() for x in batches[name]['x']+[batches[name]['y']])
    scalers = [MinMax().fit(x) for x in batches['train']['x']]
    target = MinMax().fit(batches['train']['y'])
    for batch in batches.values():
        batch['scaled_x'] = [scaler.transform(x) for scaler, x in zip(scalers, batch['x'])]
        batch['scaled_y'] = target.transform(batch['y'])
    return batches, scalers, target


def fit_model(model, training, validation, max_epochs=200, verbose=0):
    """Validation controls stopping; callers must keep test rows separate."""
    callback = keras.callbacks.EarlyStopping(monitor='val_loss', patience=10,
        min_delta=0, mode='min', restore_best_weights=True)
    return model.fit(training['scaled_x'], training['scaled_y'],
        validation_data=(validation['scaled_x'], validation['scaled_y']),
        batch_size=32, epochs=max_epochs, shuffle=True, callbacks=[callback], verbose=verbose)
