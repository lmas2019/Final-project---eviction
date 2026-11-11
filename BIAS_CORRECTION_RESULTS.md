# Can we correct systematic forecast errors?

November 10, 2026. **Yes, calibration is worth testing, but the errors do not all have the same sign, and reducing bias is different from reducing absolute error.** These follow-ups were specified after inspecting previous outcomes and remain exploratory. No correction has been deployed.

## What the original observation reveals

Across the original 19 evaluation months, the regression's area-average rate was too high in 12 months and too low in seven. It was not uniformly high. The original validation's average signed rate error was -0.027, essentially zero; its median tract-month error was +0.399. These statistics can differ because a few large underpredictions offset many smaller overpredictions.

Several plausible explanations merit checking rather than treating any one as established:

- Squared-error training aims at a conditional mean, while our headline MAE rewards a conditional median. With nonnegative, uneven filing counts, a mean forecast can exceed many realized observations without an equally large overall mean bias.
- Recent filing history lags the target and can react slowly when pressure rises or falls. Static housing conditions cannot identify a sudden local payment shock.
- Pooling tracts and correlated indicators can smooth area-specific extremes. A single global adjustment cannot repair every geographic error.
- Unknown coverage and revisions remain additional data limitations. The deficit between geocoded and town totals is not a justified percentage correction to each tract.

An intercept is already learned in regression. Subtracting its average in-sample residual would usually do little; calibration must use earlier out-of-sample forecasts and their subsequently observed outcomes.

## Timing correction to the experiment

While investigating, we found that the first experiment selected models using validation through December 2024, then started evaluation in January 2025. Under the declared two-month label delay, December outcomes were not available until February 1, 2025. The rolling training dates were checked, but model-selection availability had not been checked. This was a mistake in the original evaluation timing.

Version 2 preserves all original files and shifts evaluation to **March 2025-September 2026**, ensuring full validation availability under both original and slower reporting assumptions. January and April 2026 remain excluded for missing dynamic inputs. Every method now evaluates on **544 common rows: 32 tracts x 17 months**. Selection availability and training availability are both verified. Predictions for retained months are unchanged because the selected settings and fitting data are unchanged; the corrected aggregate scores use the shorter period.

Specification: `model_experiment_spec_v2.json`. Current model results: `output/panel_experiment_v2/`. Original v1 scores/maps are historical exploratory artifacts and should not be cited as the corrected comparison. The corrected baseline MAE is 2.099 versus uncorrected selected-regression MAE 2.147.

## Correction rules and results

Four rules were fixed before scoring the calibration follow-up. Each subtracts a signed prior-error estimate from the raw prediction, then clips at zero. Positive offsets reduce forecasts; negative offsets increase them. All evaluation outcomes used for rolling correction must have become available before the new forecast origin. We use original, not recursively corrected, out-of-sample errors to estimate offsets.

| Method | MAE rate | Mean signed rate error | RMSE rate |
|---|---:|---:|---:|
| Six-month historical baseline | 2.099 | +0.107 | 3.124 |
| Uncorrected selected regression | 2.147 | +0.187 | 3.127 |
| Subtract fixed validation mean error | 2.154 | +0.214 | 3.129 |
| Subtract fixed validation median error | 2.069 | -0.212 | 3.129 |
| Subtract rolling six-month mean error | 2.113 | -0.019 | 3.147 |
| Subtract rolling six-month median error | 2.061 | -0.476 | 3.171 |

Units are filing cases per 1,000 estimated 2021 renter households. Positive signed error means overprediction. The corrected evaluation's original regression overpredicts the area-average rate in 12 months and underpredicts in five.

The **fixed median correction subtracts about 0.399** from each forecast, a value estimated entirely from validation. It reduces regression MAE by about 3.6%, and is about 1.4% better than the historical baseline on this period. A rolling median slightly improves MAE further, but has more negative average error and worse RMSE. Reporting only its MAE would hide an important underprediction trade-off.

The rolling mean correction nearly eliminates overall average bias but does not beat the baseline on MAE. Thus “correct it” needs a precise objective: accurately estimating aggregate demand, reducing typical tract error, and avoiding underestimation of support needs are not identical objectives. Weighted errors and practical service costs should guide a future partner-approved choice.

## Interpretation

There is a promising **calibration hypothesis**, not a proven new winner. We examined these corrections after seeing earlier evaluation outcomes. Even though each rolling offset uses only earlier available labels, choosing a favored rule from this retrospective table risks selection bias. All four results are retained; none is automatically installed as the final forecast. Prospective snapshots or a genuinely new evaluation period are needed to confirm the small improvement.

The follow-up intentionally uses one global rate adjustment. It does not redistribute unknown cases, compensate for unexplained geocoding loss, or establish calibrated household probabilities. Newer ACS and direct pre-filing distress indicators remain substantive priorities.

## Reproduce and inspect

```powershell
.venv/Scripts/python.exe scripts/run_panel_experiment.py
.venv/Scripts/python.exe scripts/verify_panel_experiment.py
.venv/Scripts/python.exe scripts/test_bias_correction.py
```

Outputs in `output/bias_correction/` include all predictions, monthly and tract signed errors, calibration availability dates and a diagnostic chart. A future-error perturbation check verifies that changing unavailable errors cannot alter an earlier rolling correction. Current uncalibrated maps can be rebuilt with `scripts/build_map_atlas.py` into `output/map_atlas_v2/`; original maps are retained.
