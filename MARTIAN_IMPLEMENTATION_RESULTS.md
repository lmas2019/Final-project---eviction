# MARTIAN implementation checks

Completed December 1, 2026. Step 3 implements and verifies the author-compatible network. This is not a held-out forecasting evaluation or completion of the Dallas replication.

## What is implemented

`scripts/martian_network.py` contains the two 16-unit LSTM branches, the ACS MLP, six-value fusion and sigmoid output. The primary network has 3,557 parameters; the ten-employment-feature sensitivity has 3,493. The archived author function and our network produce matching predictions with identical weights and inputs (absolute tolerance 1e-7).

The fold loader reads the versioned availability and fold registries, assembles the six-month histories in chronological order, selects the ACS vintage by origin date and fits all input/target scalers on training data only. Validation/test inputs can exceed training ranges without clipping. Missing source values are excluded rather than replaced with zero. Training uses the recorded Adam/MSE settings, batch size 32, up to 200 epochs and validation-loss early stopping with patience 10 and best-weight restoration. Tests exercised the fitting and callback path for two epochs; the full 200-epoch experiment has not run.

## Checks and evidence

The May 2025 primary fold, paper gap 1, contains 4,800 training, 576 validation and 576 test rows. Only training and a small validation subset were used for numerical acceptance checks; test outcomes were not scored or used to choose settings.

- Correct input, branch and fusion dimensions and parameter counts.
- Author-function numerical parity after transferring identical weights.
- Finite, connected gradients for every trainable tensor.
- Lower loss after 100 updates on 32 observed training examples.
- Finite two-epoch fitting and validation losses.
- Sigmoid bounds, inverse-scaling bounds and scaler round-trip accuracy.
- Constant-feature handling without division by zero.
- Matching predictions after saving and reloading a Keras checkpoint.
- Reproducible initialization for a fixed seed in this runtime.
- A successful forward pass through the ten-feature sensitivity network.
- Training/validation date separation, assumed label availability and row-count agreement with the fold registry.

The batch-loss decrease is a software learning check, not evidence of predictive performance. The checkpoint `output/martian_implementation_v1/smoke_test_only.keras` is explicitly a smoke-test artifact and must not feed the dashboard.

A later-fold check uses February 2026, gap 3, to exercise the 2024 ACS vintage and source missingness. Its primary test block is empty because unemployment history is unavailable; the employment-only sensitivity has 567 eligible test examples. See `additional_fold_checks.json` for counts.

## Reproduce

From the project directory in PowerShell:

```powershell
.\.venv-martian-x64\Scripts\python.exe scripts\verify_martian_network.py
```

The isolated environment uses Python 3.12.14, TensorFlow 2.22.0 and Keras 3.15.1. The interpreter/package platform is Windows AMD64 on an ARM64 host. Exact installed dependencies are saved in `requirements-martian-lock.txt`; `pip check` passed. The environment is excluded from Git and is outside OneDrive. Existing project environment and raw downloads were preserved.

Evidence is under `output/martian_implementation_v1/`: `implementation_checks.json`, `additional_fold_checks.json`, `model_summary.txt`, scaler state and the smoke-test checkpoint. These generated artifacts stay local under the existing Git ignore rules.

## Remaining work

Step 4 is the full release-aware walk-forward evaluation for gaps 1, 2 and 3 with matched historical and regression/tree benchmarks. Repeat seeds, ablations and geographic transfer follow in step 5. Missing author preprocessing helpers, direct subject-table validation of derived ACS variables, incomplete labor windows, reconstructed vintages and fold policy remain documented limitations. Keep 211 out of the core replication until its evaluation is complete.
