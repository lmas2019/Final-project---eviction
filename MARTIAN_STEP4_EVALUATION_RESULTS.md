# MARTIAN step 4: chronological benchmark evaluation

Completed December 1, 2026. This is a single-seed, retrospective New Haven County adaptation of the Dallas method. Step 4 is complete; repeated seeds, branch ablations and geographic transfer remain step 5. It is not an exact Dallas-data reproduction or a prospectively issued forecast.

## Main findings

| Target timing | MARTIAN mean-fold RMSE | Trailing-six mean-fold RMSE | MARTIAN increase-event recall @3 |
| --- | --- | --- | --- |
| Prior-month nowcast | 1.852 | 1.881 | 0.000 |
| Issue-month forecast | 1.836 | 1.858 | 0.000 |
| Following-month forecast | 1.840 | 1.831 | 0.000 |

The following-month result shows no consistent count-error advantage over the six-month average in this first seed. The predeclared mean-fold RMSE is slightly worse for MARTIAN; pooled RMSE is fractionally better, while MAE is worse. All three summaries are retained below. The rate-ranked emerging lists also require review: tiny, uncertain household estimates can dominate them, and the illustrative two-case event rule excludes a one-case increase in a small area. These are separate issues from fitting the neural network. The locked comparison and the post-hoc reliability audit are both retained.

## Evaluation design

Every prediction is compared with the actual count for one target calendar month. Moving averages are comparison methods and alert references, not smoothed outcomes.

Ten methods were evaluated on identical tract/origin keys within each input version and horizon: latest available filings, trailing-three and trailing-six averages, previous-year same-target-month filings, ridge, random forest, histogram gradient boosting, flat MLP, single LSTM and MARTIAN. Architecture, dates and hyperparameters were fixed before evaluating test predictions. Ridge alpha was chosen from the recorded four-value grid using fold validation only. Seed 1710 was fixed; no best-seed selection, post-hoc correction, test-driven tuning or dashboard model replacement was performed.

Each model was fitted once at each three-month block's start, with expanding historical training data and the latest three eligible, label-available validation origins. Weights and training-only scalers stayed fixed within a block; input histories updated at each origin. Every neural model used validation early stopping, up to 200 epochs, patience 10 and best-weight restoration. Available outcomes come from a saved retrospective source; historical publication lags are assumptions and revisions are not reconstructed. Earlier project analyses examined these historical periods, so interpret this as exploratory retrospective validation.

## Timing and coverage

The six filing months end two months before the issue month; labor ends three months before it. Consequently the paper's gap labels must not be mistaken for months after issuance:

| Paper gap | Interpretation from issue date |
| --- | --- |
| 1 | Prior-month nowcast |
| 2 | Issue-month forecast |
| 3 | Following-month forecast |

Five planned test blocks span issue months May 2025 through July 2026. The primary eleven-labor-feature model has nine eligible origins (May-December 2025 and July 2026), 1,725 predictions per horizon per method, and four nonempty folds. January-June 2026 are excluded because October 2025 unemployment is missing. Some folds are partial, so both equal-fold and pooled metrics are saved.

The employment-only sensitivity retains ten labor variables and all fifteen issue months, yielding 2,862 predictions per horizon per method and five nonempty folds. ACS percentage denominators are undefined for six 2021-vintage and nine 2024-vintage tracts, leaving 192 and 189 complete cases respectively. They are not filled with zeros. Coverage counts refer to tract/month examples, not independent households.

There are 270 completed method/fold jobs and 137,610 saved predictions across both input versions, all methods and all horizons. Independent checks verified equality of outcomes to the acquired source, common keys, date alignment, missingness, neural output bounds, recomputed RMSE and all twelve locked source hashes. Source reporting completeness and geocoding remain limitations.

## Primary results

The author-style score averages count RMSE and Spearman over nonempty folds. Pooled RMSE/MAE weight tract/month examples equally. Mean origin Spearman measures geographic count ranking within each issuance. Rate metrics use cases per 1,000 fixed 2017-2021 renter-occupied households; these are filing rates, not household eviction probabilities.


First-block split sizes (fit date May 1, 2025); later folds expand training chronologically:

| Gap | Training rows | Validation rows | Test rows | Validation issue months |
| --- | --- | --- | --- | --- |
| 1 | 4800 | 576 | 576 | 2025-02,2025-03,2025-04 |
| 2 | 4608 | 576 | 576 | 2025-01,2025-02,2025-03 |
| 3 | 4416 | 576 | 576 | 2024-12,2025-01,2025-02 |

### Gap 1

| Method | Mean fold RMSE | Pooled RMSE | MAE | Mean origin Spearman | Rate MAE / 1,000 |
| --- | --- | --- | --- | --- | --- |
| hist_gradient_boosting | 1.840 | 1.838 | 1.259 | 0.748 | 2.912 |
| random_forest | 1.852 | 1.845 | 1.268 | 0.755 | 2.832 |
| MARTIAN | 1.852 | 1.853 | 1.264 | 0.746 | 3.199 |
| trailing6 | 1.881 | 1.886 | 1.245 | 0.740 | 2.631 |
| single_LSTM | 1.909 | 1.864 | 1.284 | 0.742 | 3.180 |
| flat_MLP | 1.959 | 1.924 | 1.275 | 0.738 | 3.006 |
| ridge | 1.974 | 1.910 | 1.291 | 0.750 | 3.152 |
| trailing3 | 1.992 | 1.985 | 1.300 | 0.709 | 2.764 |
| latest | 2.342 | 2.360 | 1.489 | 0.620 | 3.036 |
| seasonal | 2.542 | 2.585 | 1.574 | 0.656 | 3.183 |

### Gap 2

| Method | Mean fold RMSE | Pooled RMSE | MAE | Mean origin Spearman | Rate MAE / 1,000 |
| --- | --- | --- | --- | --- | --- |
| hist_gradient_boosting | 1.811 | 1.814 | 1.228 | 0.755 | 2.876 |
| random_forest | 1.834 | 1.827 | 1.239 | 0.763 | 2.772 |
| MARTIAN | 1.836 | 1.846 | 1.260 | 0.754 | 3.280 |
| trailing6 | 1.858 | 1.869 | 1.213 | 0.749 | 2.620 |
| ridge | 1.866 | 1.852 | 1.249 | 0.756 | 3.153 |
| single_LSTM | 1.932 | 1.908 | 1.370 | 0.747 | 3.604 |
| trailing3 | 1.958 | 1.971 | 1.264 | 0.714 | 2.685 |
| flat_MLP | 1.987 | 1.929 | 1.317 | 0.740 | 3.249 |
| latest | 2.365 | 2.376 | 1.483 | 0.637 | 3.005 |
| seasonal | 2.569 | 2.600 | 1.568 | 0.667 | 3.255 |

### Gap 3

| Method | Mean fold RMSE | Pooled RMSE | MAE | Mean origin Spearman | Rate MAE / 1,000 |
| --- | --- | --- | --- | --- | --- |
| trailing6 | 1.831 | 1.856 | 1.205 | 0.738 | 2.625 |
| MARTIAN | 1.840 | 1.852 | 1.267 | 0.742 | 3.519 |
| hist_gradient_boosting | 1.848 | 1.847 | 1.236 | 0.745 | 2.910 |
| random_forest | 1.874 | 1.853 | 1.242 | 0.751 | 2.743 |
| single_LSTM | 1.879 | 1.873 | 1.302 | 0.738 | 3.365 |
| ridge | 1.914 | 1.883 | 1.303 | 0.747 | 3.090 |
| flat_MLP | 1.920 | 1.909 | 1.306 | 0.738 | 3.327 |
| trailing3 | 1.927 | 1.967 | 1.257 | 0.711 | 2.599 |
| latest | 2.379 | 2.356 | 1.446 | 0.629 | 2.900 |
| seasonal | 2.538 | 2.602 | 1.578 | 0.648 | 3.195 |

## Comparison with simple history


Gap 1: MARTIAN mean-fold RMSE is 1.852, versus 1.881 for trailing-six (1.5% lower). MARTIAN pooled prediction-minus-actual bias is 0.173 cases per tract/month.

Gap 2: MARTIAN mean-fold RMSE is 1.836, versus 1.858 for trailing-six (1.2% lower). MARTIAN pooled prediction-minus-actual bias is 0.270 cases per tract/month.

Gap 3: MARTIAN mean-fold RMSE is 1.840, versus 1.831 for trailing-six (0.5% higher). MARTIAN pooled prediction-minus-actual bias is 0.256 cases per tract/month.

## Geographic planning diagnostics

All top-three/top-five lists rank by filing rate per 1,000 fixed renter households to reduce tract-size bias. Emerging lists rank the predicted rate increase over the latest available trailing-three filing mean, frozen at issuance. Sustained level and emerging increase lists are separate diagnostics; no intervention type is inferred.

The illustrative increase event requires at least two additional cases AND two additional cases per 1,000 renters above that reference. This threshold is not a validated definition of need. Overlap measures exact agreement with the actual top three; event recall measures how many qualifying increases are covered by three alerts. A zero is a measured failure, while an origin with no qualifying events has undefined recall and is omitted from that recall mean. Ties are resolved by GEOID. These are retrospective diagnostics, not demonstrated warning time or prevention benefits.


| Gap | Method | Rate Spearman | Level top-3 overlap | Increase top-3 overlap | Increase-event recall @3 |
| --- | --- | --- | --- | --- | --- |
| 1 | MARTIAN | 0.244 | 0.222 | 0.185 | 0.000 |
| 1 | hist_gradient_boosting | 0.350 | 0.222 | 0.111 | 0.000 |
| 1 | random_forest | 0.412 | 0.185 | 0.074 | 0.000 |
| 1 | ridge | 0.484 | 0.222 | 0.037 | 0.035 |
| 1 | trailing6 | 0.441 | 0.296 | 0.259 | 0.022 |
| 2 | MARTIAN | 0.235 | 0.259 | 0.148 | 0.000 |
| 2 | hist_gradient_boosting | 0.352 | 0.222 | 0.185 | 0.000 |
| 2 | random_forest | 0.411 | 0.185 | 0.185 | 0.000 |
| 2 | ridge | 0.443 | 0.148 | 0.111 | 0.024 |
| 2 | trailing6 | 0.449 | 0.259 | 0.222 | 0.019 |
| 3 | MARTIAN | 0.185 | 0.037 | 0.037 | 0.000 |
| 3 | hist_gradient_boosting | 0.334 | 0.074 | 0.111 | 0.000 |
| 3 | random_forest | 0.399 | 0.111 | 0.074 | 0.000 |
| 3 | ridge | 0.382 | 0.148 | 0.074 | 0.007 |
| 3 | trailing6 | 0.431 | 0.111 | 0.037 | 0.000 |

## Reliability of rate-based shortlists

A post-hoc context audit preserves every registered prediction, ranking and threshold. Tiny renter denominators can dominate the rate lists. For example, tract 09009180602 has a 2017-2021 renter estimate of 8 with a 90% margin of error of 16. The May 2025 MARTIAN nowcast of 0.659 filings above a zero reference becomes about 82 expected additional cases per 1,000 estimated renters; the actual target was one filing. That single filing does not meet the illustrative two-case event threshold. Thus a zero threshold-event recall is conditional on that definition and does not by itself resolve whether support would be worthwhile there.

The later renter estimate is 122 with a margin of error of 76, but it was not yet published at that May 2025 issue date. These are uncertain survey estimates; their difference is not proof of actual population growth. Keep count, denominator, vintage and uncertainty visible beside a rate. A low-exposure flag below 100 is descriptive, not a new exclusion rule. Lists select exactly three candidates even when none meets the predicted-event threshold; a future operational policy should review abstention as well as exposure reliability.


| Gap | Selected share with <100 renters | Selected share with MOE > estimate | Selected share forecasting <1 case |
| --- | --- | --- | --- |
| 1 | 1.000 | 0.519 | 1.000 |
| 2 | 1.000 | 0.556 | 1.000 |
| 3 | 1.000 | 0.556 | 1.000 |

See selected_top3_with_denominator_context.csv and shortlist_reliability_summary.csv. The audit shows denominators from the two archived released vintages as context without reranking; it does not reconstruct intermediate annual releases. Step 5 should review intervening ACS vintages, exposure uncertainty and the goal-alignment of event thresholds; revisions must be separately labeled rather than replacing this locked result.

## Employment-only sensitivity

The full fifteen-month sensitivity scores cover additional months and must not be compared directly to nine-month primary scores as evidence of feature benefit. `employment_sensitivity_on_primary_keys.csv` evaluates every employment-only method on exactly the primary keys. The table below compares pooled RMSE on those matched keys. Dropping unemployment also changes the eligible training/validation histories, so this is not an isolated causal effect or the paired branch ablation planned in step 5.


| Gap | Primary pooled RMSE | Employment-only pooled RMSE, same keys |
| --- | --- | --- |
| 1 | 1.853 | 1.840 |
| 2 | 1.846 | 1.828 |
| 3 | 1.852 | 1.850 |

All sensitivity scores and per-origin/metro/tract-size errors are in the saved tables. Descriptive paired-origin bootstrap differences against each benchmark are saved in `paired_origin_bootstrap.csv`; their percentile ranges do not account fully for serial dependence, few observed months or model fitting uncertainty and must not be presented as formal evidence of generalization.

## Training and limitations


The 81 neural fits ran between 23 and 200 epochs. Every seed/model/fold checkpoint, training history, scaler and selected ridge alpha is retained. The sigmoid output constrains neural forecasts to the training target range, so counts above the training maximum cannot be produced. Training-range exceedances and raw negative ridge predictions are reported rather than corrected.

| Gap | Negative ridge predictions retained |
| --- | --- |
| 1 | 285 |
| 2 | 275 |
| 3 | 127 |

The author repository omits `myutils`, original preprocessing, data and environment versions. ACS inputs are derived from acquired detailed cells; direct numeric agreement with original subject-table exports is still pending. Split and timing logic are documented reconstructions. This experiment uses two archived ACS vintages rather than all historical annual releases. Under these block dates and validation windows, training origins all use the older ACS vintage; 2024 ACS first appears in later validation/test inputs. In particular, the primary July 2026 test follows a May fit using only older complete histories. This is a covariate-shift test as well as a later-period forecast. A jump caused by a newly released ACS estimate must not be interpreted automatically as new housing distress. A paired fixed-2021-vintage sensitivity should be examined in step 5. The short and incomplete primary calendar, repeated tract observations, shared metro predictors, possible source revisions and missing ACS ratios limit interpretation. Count accuracy and emerging-increase capture can disagree; a low RMSE alone does not establish usefulness for outreach.

The expanded Dallas benchmark suite (SVR, XGBoost, LightGBM, GRU, TabNet) is not included. The agreed minimum suite is complete. 211 is excluded throughout.

## Reproduction and next step

Run `scripts/evaluate_martian_step4.py` in `.venv-martian-x64` to resume completed jobs, then `scripts/verify_martian_step4.py`, `scripts/audit_martian_shortlists.py` and this report generator. For optional faster workers, reproduce the cache and data-thread equivalence checks with verify_martian_fold_cache.py and verify_martian_threadpool.py. The disjoint-model worker helper can run separate method groups concurrently, with one final `--summarize-only` aggregation after all workers finish. The cached loader was verified exactly equal to the original inputs/scalers. Later workers bounded the data-loader thread pool to two after a shuffled 20-epoch check showed zero weight difference; minibatches and training rules were unchanged. Computational step grouping and LSTM unrolling were tested but not enabled. The original training runner and manifest are preserved. A JSON-boolean export fix and resume compatibility patch are documented with original/patched hashes and a diff in reporting_fix_provenance.json; no fitted weights, predictions or metric definitions changed. The run manifest locks code/spec hashes, seed, models and metric definitions; installed versions are in `requirements-martian-lock.txt`. Recorded wall times include a tool/device interruption and should not be treated as a computation-speed benchmark.

Results are under `output/martian_step4_v1/`: `summary_metrics.csv`, `fold_metrics.csv`, `origin_metrics.csv`, `planning_metrics_by_origin.csv`, `subgroup_metrics.csv`, `all_predictions.csv`, `training_registry.csv`, `evaluation_checks.json` and `independent_verification.json`, plus individual checkpoints and histories. These generated artifacts stay local under existing Git ignore rules.

Next is step 5: specify the exposure/ACS-vintage and alert-definition sensitivities, then repeat the predefined seeds, compare paired branch ablations and perform the geographic transfer check before final replication conclusions or dashboard integration. Preserve this locked comparison when exploring revised metrics. Do not pick a favored method from this first seed and call it settled.
