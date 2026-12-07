"""Step 3 acceptance checks; not a held-out forecasting experiment."""
import ast
import hashlib
import json
import platform
from pathlib import Path
import subprocess
import time
import numpy as np
from martian_network import ROOT, configure, build_model, load_fold, fit_model, MinMax, tf, keras


def main():
    started = time.time()
    configure()
    out = ROOT/'output/martian_implementation_v1'
    out.mkdir(parents=True, exist_ok=True)
    batches, scalers, target = load_fold()
    model = build_model()
    assert model.count_params() == 3557
    # Build the archived author function without executing its fitting/prediction.
    tree = ast.parse((ROOT/'data/literature/martian/author_code/MARTIAN.py').read_text())
    function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'MultiView_model')
    stop = next(i for i, node in enumerate(function.body) if isinstance(node, ast.Expr)
                and isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Attribute)
                and node.value.func.attr == 'fit')
    function.body = function.body[:stop] + [ast.Return(value=ast.Name(id='model', ctx=ast.Load()))]
    module = ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[]))
    namespace = {'np': np, 'tf': tf, 'Model': keras.Model,
        'Input': keras.Input, 'Dense': keras.layers.Dense, 'LSTM': keras.layers.LSTM,
        'Concatenate': keras.layers.Concatenate, 'EarlyStopping': keras.callbacks.EarlyStopping}
    exec(compile(module, '<archived-author-function-build-only>', 'exec'), namespace)
    tr, va, te = [batches[k] for k in ['train', 'validation', 'test']]
    author = namespace['MultiView_model'](*tr['scaled_x'], tr['scaled_y'],
        *va['scaled_x'], va['scaled_y'], *te['scaled_x'])
    assert author.count_params() == model.count_params()
    assert [tuple(w.shape) for w in author.weights] == [tuple(w.shape) for w in model.weights]
    author.set_weights(model.get_weights())
    parity_inputs = [x[:32] for x in tr['scaled_x']]
    np.testing.assert_allclose(author(parity_inputs).numpy(), model(parity_inputs).numpy(), atol=1e-7)
    shapes = {name: list(model.get_layer(name).output.shape) for name in
              ['filing_representation', 'labor_representation', 'acs_representation', 'fusion']}
    assert [s[-1] for s in shapes.values()] == [4, 1, 1, 6]
    small = [x[:32] for x in batches['train']['scaled_x']]
    y = batches['train']['scaled_y'][:32]
    initial = model(small, training=False).numpy()
    before = float(np.mean((initial-y)**2))
    # Gradient connectivity checks all three input branches and fusion.
    with tf.GradientTape() as tape:
        loss = tf.reduce_mean(tf.square(model(small, training=True)-y))
    gradients = tape.gradient(loss, model.trainable_weights)
    assert all(g is not None and bool(tf.reduce_all(tf.math.is_finite(g))) for g in gradients)
    for _ in range(100):
        assert np.isfinite(model.train_on_batch(small, y))
    final = model(small, training=False).numpy()
    after = float(np.mean((final-y)**2))
    assert after < before, (before, after)
    assert final.shape == (32, 1) and np.all((final >= 0) & (final <= 1))
    inverse = target.inverse(final)
    assert inverse.min() >= target.minimum[0] and inverse.max() <= target.maximum[0]
    assert np.allclose(target.inverse(target.transform(batches['train']['y'])), batches['train']['y'], atol=1e-5)
    constant = MinMax().fit(np.ones((3, 1), dtype='float32'))
    assert constant.transform(np.ones((3, 1))).sum() == 0
    assert constant.transform(np.array([[2]], dtype='float32'))[0, 0] == 1
    # Exercise the actual fit/validation/callback path on a small observed subset.
    fresh = build_model()
    tiny_train = {'scaled_x': small, 'scaled_y': y}
    tiny_val = {'scaled_x': [x[:32] for x in batches['validation']['scaled_x']],
                'scaled_y': batches['validation']['scaled_y'][:32]}
    history = fit_model(fresh, tiny_train, tiny_val, max_epochs=2)
    assert all(np.isfinite(v).all() for v in history.history.values())
    checkpoint = out/'smoke_test_only.keras'
    fresh.save(checkpoint)
    restored = keras.models.load_model(checkpoint)
    np.testing.assert_allclose(fresh(small).numpy(), restored(small).numpy(), atol=1e-7)
    sensitivity = build_model(10)
    assert sensitivity.count_params() == 3493
    sx = [small[0], small[1][:, :, [i for i in range(11) if i != 6]], small[2]]
    assert np.isfinite(sensitivity(sx).numpy()).all()
    # Seeded initialization should reproduce predictions exactly in this runtime.
    keras.utils.set_random_seed(1710)
    seeded_a = build_model()(small).numpy()
    keras.utils.set_random_seed(1710)
    seeded_b = build_model()(small).numpy()
    np.testing.assert_array_equal(seeded_a, seeded_b)
    (out/'model_summary.txt').write_text('\n'.join([]))
    with (out/'model_summary.txt').open('w', encoding='utf-8') as handle:
        model.summary(print_fn=lambda line: handle.write(line+'\n'))
    (out/'scalers_smoke_fold.json').write_text(json.dumps({'inputs': [s.state() for s in scalers], 'target': target.state()}, indent=2))
    lock = subprocess.check_output([__import__('sys').executable, '-m', 'pip', 'freeze'], text=True)
    (ROOT/'requirements-martian-lock.txt').write_text(lock)
    report = {'status': 'passed', 'purpose': 'Implementation checks only; no held-out model evaluation',
        'python': platform.python_version(), 'machine': platform.machine(),
        'tensorflow': tf.__version__, 'keras': keras.__version__, 'parameters': model.count_params(),
        'sensitivity_parameters': sensitivity.count_params(), 'branch_shapes': shapes,
        'fold': '2025-05', 'gap': 1, 'seed': 1710,
        'split_rows': {k: len(v['keys']) for k, v in batches.items()},
        'training_only_batch_size': 32, 'training_only_updates': 100,
        'initial_batch_mse': before, 'final_batch_mse': after,
        'fit_path_epochs': 2, 'validation_loss': history.history['val_loss'],
        'all_gradient_tensors_finite_and_connected': True,
        'archived_author_forward_parity': True, 'save_reload_predictions_match': True, 'seeded_initialization_matches': True,
        'target_train_min': float(target.minimum[0]), 'target_train_max': float(target.maximum[0]),
        'spec_sha256': hashlib.sha256((ROOT/'martian_architecture_v1_spec.json').read_bytes()).hexdigest(),
        'elapsed_seconds': round(time.time()-started, 2)}
    (out/'implementation_checks.json').write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
