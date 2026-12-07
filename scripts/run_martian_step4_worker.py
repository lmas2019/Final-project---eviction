"""Run disjoint model groups concurrently; aggregate once all workers finish."""
import argparse
import json
import hashlib
from types import SimpleNamespace
import evaluate_martian_step4 as evaluation

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--models', nargs='+', required=True, choices=evaluation.MODELS)
    parser.add_argument('--sensitivity', choices=['full_11_labor', 'employment_only_10'])
    args = parser.parse_args()
    from martian_fold_cache import load_fold
    assert (evaluation.OUT/'fold_cache_equivalence.json').exists(), 'Verify loader equivalence first'
    evaluation.load_fold = load_fold
    # Bound only data-loading concurrency; batching and shuffle remain Keras defaults.
    assert (evaluation.OUT/'threadpool_equivalence.json').exists()
    from keras.src.trainers.data_adapters.array_data_adapter import ArrayDataAdapter
    original_dataset = ArrayDataAdapter.get_tf_dataset
    def bounded_dataset(self):
        dataset = original_dataset(self)
        options = evaluation.tf.data.Options()
        options.threading.private_threadpool_size = 2
        options.threading.max_intra_op_parallelism = 2
        return dataset.with_options(options)
    ArrayDataAdapter.get_tf_dataset = bounded_dataset
    (evaluation.OUT/'execution_optimization.json').write_text(json.dumps({
        'change': 'Vectorized cached data assembly only; original/scaled arrays and scalers verified exactly equal',
        'cache_module_sha256': hashlib.sha256((evaluation.ROOT/'scripts/martian_fold_cache.py').read_bytes()).hexdigest(),
        'training_settings_unchanged': True, 'later_worker_data_threadpool': 2,
        'threadpool_equivalence': 'threadpool_equivalence.json; zero weight difference on 20-epoch shuffled check',
        'execution_grouping_enabled': False, 'lstm_unrolling_enabled': False}, indent=2))
    # Aggregation must follow completion of every disjoint worker.
    evaluation.summarize = lambda: evaluation.emit('Worker group complete: '+','.join(args.models))
    evaluation.run(SimpleNamespace(sensitivity=args.sensitivity, models=args.models))
