# First tract-level regression experiment

Timing correction and follow-up, November 10, 2026: the tables below describe archived v1 results. V1 model selection used December validation labels before they were available at the January evaluation start. The corrected v2 evaluation begins March 2025 (544 rows), with baseline MAE 2.099 and selected regression 2.147. See `BIAS_CORRECTION_RESULTS.md` and `output/panel_experiment_v2/` for current scores and exploratory calibration results. Original artifacts are retained for transparency.

Completed November 10, 2026. **No consistent improvement over the strongest historical baseline was found.** This is an exploratory retrospective result using revised public snapshots and assumed publication lags.

## What was fitted

The design was saved in `model_experiment_spec.json` before the first panel-model fit. Ordinary multiple linear regression and standardized ridge regression were compared across four predeclared input groups:

1. Filing history and seasonal calendar terms.
2. Above plus severe rent burden, household poverty, and renter households in buildings with 5+ units.
3. Above plus city unemployment, three-month unemployment change, and twelve-month city rent growth.
4. Above plus four-week average state initial and continued claims.

Historical benchmarks were latest available filings, three-/six-month means, and the same month last year. Ridge strength was selected from 0.1, 1, 10, and 100 using validation data only. Scaling was fitted on each training window, never on future evaluation inputs. All learned predictions were clipped at zero under a rule declared before fitting; raw prediction errors/negative counts are also retained.

Training starts January 2023. Each forecast uses an expanding set of earlier months whose target labels were assumed available by that forecast origin. Validation is July-December 2024. Evaluation is January 2025-September 2026, omitting January/April 2026 because of missing unemployment-derived inputs. All methods fit/score on common eligible rows. Evaluation has **19 months x 32 tracts = 608 forecasts per method**. Hyperparameters remain fixed after validation; earlier evaluation labels can enter later rolling fits once assumed released, which emulates scheduled updating without test-based tuning.

The target is geocoded filing cases per 1,000 estimated 2021 renter households. These are not individual eviction probabilities. A rate MAE of 2.11 means average absolute rate error of about 2.11 filings per 1,000 estimated renter households per tract-month. Count error is computed separately; tract MAEs cannot simply be added to infer city-total MAE.

## Main results

| Method | Evaluation MAE, filing rate | RMSE, filing rate | Mean absolute case-count error per tract-month |
|---|---:|---:|---:|
| Six-month historical mean (validation-selected baseline) | **2.108** | 3.134 | **1.929** |
| OLS with history + structural conditions (validation-selected regression) | 2.137 | **3.088** | 2.012 |
| Ridge with history + structure + dynamics, alpha 100 | 2.134 | 3.113 | 2.016 |
| Ridge with all groups, alpha 100 | 2.139 | 3.127 | 2.023 |
| Three-month historical mean | 2.246 | 3.376 | 2.056 |
| Same month last year | 2.525 | 3.914 | 2.464 |
| Latest available observation | 2.660 | 4.120 | 2.438 |

The validation-selected regression was about **1.4% worse on primary MAE** than the validation-selected baseline, though its RMSE was lower. Dynamic-feature ridge was the best learned model on evaluation MAE, but selecting it because of this evaluation ranking would be post hoc; it also failed to beat the historical baseline. Models adding state claims did not establish added value.

Validation itself favored the six-month mean (MAE 1.922) over the best learned candidate (1.937). Primary evaluation differences are small relative to month-to-month variation. A descriptive paired moving-block bootstrap gives the selected-regression minus selected-baseline MAE difference as +0.029, with a roughly [-0.064, +0.116] interval. This is not confirmatory statistical inference: months are few, some blocks bridge excluded months, the study is exploratory, and historic source revisions are unresolved.

## Sensitivities

- **Remove the three uncertain-denominator tracts:** after refitting on the remaining 29 tracts, the selected regression's MAE is 1.962 versus baseline 1.957 on the same 551 rows. It still does not outperform the baseline.
- **Slower reporting:** add one month to every monthly-source lag and seven days to the claims buffer, retaining the chosen model settings. On 544 matched tract-month rows the slower regression's MAE is 2.132 versus slower baseline 2.158. The relative ordering changes, so the conclusion is lack of a consistent winner rather than that ML can never help. On these same keys the original baseline was 2.120 and original regression 2.137; this sensitivity does not establish that delaying information improves forecasting generally.

Coefficients, monthly and geographic errors, all method predictions, raw negative predictions, and sensitivity details are saved under `output/panel_experiment/`. Coefficients describe associations conditional on correlated inputs, not causes or established intervention priorities.

## Interpretation and next decision

We now have a functioning tract-level regression experiment, not only the initial city-count pilot. The added structural/economic indicators did not deliver a robust predictive gain in this sample. Do not keep adding variables solely to beat this inspected period. The strongest next substantive data improvement is direct, timely housing-distress information, coupled with better publication/coverage verification.

For a prototype map, a clear comparison of observed geocoded filing rates, the historical benchmark forecast and the regression forecast could help explain the project. It should not be presented as validated triage. Map creation and prospective forecasting were not part of this run.

The 2025-2026 city outcomes had been examined earlier in the project; this panel evaluation is **exploratory**, not an untouched confirmatory holdout. The current ACS vintage is old, filing totals are not fully reconciled, and lag assumptions are not actual archived release calendars. See `LIVE_UPDATE_ASSESSMENT.md` for refresh feasibility and remaining live-use gates.

## Reproduce/check

```powershell
.venv/Scripts/python.exe scripts/build_model_panel.py --extra-lag-months 1
.venv/Scripts/python.exe scripts/run_panel_experiment.py
.venv/Scripts/python.exe scripts/verify_panel_experiment.py
```

To regenerate only the figure, without refitting, run `scripts/render_panel_results.py`. The comparison chart was visually checked. Independent verification passed for all recorded fit-label dates, shared evaluation keys across twelve retained methods, recomputed MAEs, validation-based selection, nonnegative output handling, and exclusion of uncertain tracts in the specified sensitivity. No original pilot results were overwritten.
