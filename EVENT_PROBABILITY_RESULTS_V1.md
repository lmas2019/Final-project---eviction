# Material-increase probability experiment

Exploratory retrospective comparison on already-inspected outcomes. This fits a separate binary-event model; original point forecasts and prior results are preserved without correction. No prospective performance or operational confidence claim is supported.

## Task and timing

Predict whether next-month filings exceed the frozen available three-month reference by at least two cases AND two filings per 1,000 fixed 2021 renter households. This is an illustrative filing event, not a measure of household need. Train from January 2023; rolling validation July–December 2024; evaluation March 2025–September 2026, excluding missing January/April 2026 forecasts. Each evaluation method has 544 rows, 32 tracts, 17 origins and 73 events (13.42%).

Only earlier origins with labels assumed available at the forecast date enter each expanding training set. All validation labels are available by February 1, 2025, before March evaluation. Current revised snapshots and assumed t+2 reporting dates prevent a true historical as-of claim.

## Validation selection

| model | rows | events | event_rate | mean_probability | Brier | log_loss | average_precision | ROC_AUC |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| logistic_history_structural_C1 | 192 | 27 | 0.1406 | 0.1274 | 0.1170 | 0.3950 | 0.2768 | 0.5818 |
| logistic_history_structural_C0.1 | 192 | 27 | 0.1406 | 0.1284 | 0.1172 | 0.3958 | 0.2780 | 0.5787 |
| logistic_history_C1 | 192 | 27 | 0.1406 | 0.1264 | 0.1175 | 0.3964 | 0.2636 | 0.5713 |
| logistic_history_C0.1 | 192 | 27 | 0.1406 | 0.1275 | 0.1179 | 0.3973 | 0.2445 | 0.5675 |
| logistic_history_structural_C0.01 | 192 | 27 | 0.1406 | 0.1293 | 0.1191 | 0.4002 | 0.2567 | 0.5724 |
| logistic_history_C0.01 | 192 | 27 | 0.1406 | 0.1290 | 0.1196 | 0.4015 | 0.2094 | 0.5560 |
| pooled_event_frequency | 192 | 27 | 0.1406 | 0.1299 | 0.1211 | 0.4074 | 0.1205 | 0.4174 |
| tract_shrunk_event_frequency | 192 | 27 | 0.1406 | 0.1299 | 0.1215 | 0.4079 | 0.1614 | 0.5718 |

Selected baseline: **pooled_event_frequency**. Selected classifier: **logistic_history_structural_C1**. Selection uses validation Brier only and is saved before evaluation. Logistic C values 0.01, 0.1 and 1 are tested on history and history-plus-structural groups. Both include renter exposure and the effective required case increase. Training-only scaling; no class balancing, resampling or probability calibration adjustment.

The pooled baseline uses all available training event labels. The tract baseline shrinks each tract event frequency toward that pooled frequency with a fixed 20-observation weight. It uses only released training labels, not target-month outcomes.

## Probability quality on the evaluation period

| model | rows | events | event_rate | mean_probability | Brier | log_loss | average_precision | ROC_AUC |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| logistic_history_structural_C1 | 544 | 73 | 0.1342 | 0.1333 | 0.1150 | 0.3870 | 0.1831 | 0.6040 |
| pooled_event_frequency | 544 | 73 | 0.1342 | 0.1338 | 0.1165 | 0.3957 | 0.1009 | 0.3357 |
| tract_shrunk_event_frequency | 544 | 73 | 0.1342 | 0.1338 | 0.1155 | 0.3885 | 0.1533 | 0.5749 |

Lower Brier and log loss are better; average precision and ROC AUC summarize ordering. Average precision depends on event frequency. A fitted probability is not automatically calibrated. Month-level, tract-level and size-group results are saved separately; repeated areas and months are dependent.

### Fixed calibration bins for the selected classifier

| bin_low | bin_high | rows | mean_probability | observed_event_rate |
| --- | --- | --- | --- | --- |
| 0.0000 | 0.1000 | 161 | 0.0725 | 0.0932 |
| 0.1000 | 0.2000 | 315 | 0.1396 | 0.1460 |
| 0.2000 | 0.3000 | 60 | 0.2312 | 0.1667 |
| 0.3000 | 0.5000 | 8 | 0.3753 | 0.2500 |
| 0.5000 | 1.0000 | 0 | nan | nan |

Bins are [low,high), with the last including 1. Empty bins contain no evidence. Observed frequencies in this inspected sample do not establish future calibration.

## Same-capacity ranking comparison: top three

| strategy | events_selected | event_precision | event_recall | onsets_selected | case_capture | boundary_tied_origins | smallest_quartile_slots |
| --- | --- | --- | --- | --- | --- | --- | --- |
| logistic_history_structural_C1 | 10 | 0.1961 | 0.1370 | 7 | 0.1209 | 0 | 12 |
| pooled_event_frequency | 8 | 0.1569 | 0.1096 | 5 | 0.0636 | 17 | 34 |
| tract_shrunk_event_frequency | 8 | 0.1569 | 0.1096 | 6 | 0.1767 | 12 | 7 |
| original_regression_count | 8 | 0.1569 | 0.1096 | 6 | 0.2232 | 0 | 0 |
| original_regression_increase_count | 9 | 0.1765 | 0.1233 | 8 | 0.1003 | 0 | 0 |
| original_regression_increase_rate | 11 | 0.2157 | 0.1507 | 8 | 0.0558 | 0 | 24 |
| original_baseline_increase_rate | 10 | 0.1961 | 0.1370 | 8 | 0.0754 | 0 | 24 |

Capture means an event occurred in a selected tract; it does not mean services reached anyone. The pooled baseline is tied across all tracts at each origin, so its top-three membership is an ascending-GEOID bookkeeping comparison, not an informative geographic warning. Other boundary ties are recorded. Top-five results and an uncertain-denominator exclusion without refitting are included in the output; neither selects an evaluation winner.

## Fixed 0.5 probability threshold

| model | threshold | alerts | true_events | precision | recall | empty_origins |
| --- | --- | --- | --- | --- | --- | --- |
| logistic_history_structural_C1 | 0.5000 | 0 | 0 | None | 0.0000 | 17 |
| pooled_event_frequency | 0.5000 | 0 | 0 | None | 0.0000 | 17 |
| tract_shrunk_event_frequency | 0.5000 | 0 | 0 | None | 0.0000 | 17 |

The 0.5 cutoff is illustrative, not a partner-approved cost threshold. No threshold is tuned on evaluation. Empty months are reported rather than forcing alerts.

## Limits and next decision

Compare probability quality and same-capacity event capture together before considering any further model. Neither a higher event capture nor a lower Brier score alone establishes useful intervention timing. Preserve separate sustained-burden and emerging-increase views. A prospective period, reliable reporting dates, more timely distress signals and agreed review costs are still needed before operational warnings. Alternate reporting-lag sensitivity is not tested in this experiment.

Filings are cases, not unique households, completed evictions or homelessness. Fixed ACS exposure, denominator uncertainty, source coverage and unknown historical revisions remain. No causal explanation, service allocation or support recommendation is inferred.

## Artifacts and preservation

Specification: `event_probability_experiment_v1_spec.json`. Script: `scripts/run_event_probability_experiment_v1.py`. New results: `output/event_probability_experiment_v1/`. Exclusive creation and destination guards prevent overwriting. Source hashes and fit-availability audits are saved. No source refresh, deletion, deployment or external outreach.
