# Monthly ranking failure diagnostic

Exploratory analysis of already-inspected outcomes. Saved uncorrected forecasts, models and original outputs are preserved. No new model, correction or alert rule was fitted.

## Repeated small changes versus material increases

544 tract-months, 32 tracts and 17 evaluated origins. Events retain the existing two-case AND two-per-1,000 threshold against the frozen available three-month mean. Missing January/April 2026 forecasts remain absent. A non-event selection is relative to this illustrative definition; it does not establish absence of need.

| strategy | capacity | slots | events | non_events | no_increase | median_predicted_increase_cases | regression_predicted_material_events | smallest_quartile_slots |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| regression_increase_rate | 3 | 51 | 11 | 40 | 23 | 1.173 | 5 | 24 |
| regression_increase_rate | 5 | 85 | 16 | 69 | 41 | 1.562 | 5 | 32 |
| regression_increase_count | 3 | 51 | 9 | 42 | 22 | 1.930 | 5 | 0 |
| regression_increase_count | 5 | 85 | 15 | 70 | 38 | 1.776 | 5 | 3 |
| baseline_increase_rate | 3 | 51 | 10 | 41 | 23 | 0.411 | 3 | 24 |
| baseline_increase_rate | 5 | 85 | 13 | 72 | 41 | 0.377 | 3 | 33 |
| baseline_increase_count | 3 | 51 | 9 | 42 | 21 | 0.584 | 3 | 4 |
| baseline_increase_count | 5 | 85 | 17 | 68 | 35 | 0.745 | 3 | 5 |
| regression_count | 3 | 51 | 8 | 43 | 36 | -0.417 | 0 | 0 |
| regression_count | 5 | 85 | 9 | 76 | 62 | -0.155 | 2 | 0 |

The predicted-increase column always describes the regression, including rows selected by another strategy. Shortlist capacity is illustrative; no threshold or capacity is chosen using these outcomes.

### Outcomes in the regression rate-increase top three

| category | slots |
| --- | --- |
| no_increase | 23 |
| material_event | 11 |
| positive_below_both | 11 |
| count_threshold_only_failed | 4 |
| rate_threshold_only_failed | 2 |

Across these 51 slots, the median predicted increase is 1.173 cases. Only 5 predictions clear both material thresholds. Ranking a small positive change highly is different from forecasting a material increase.

### Repeated selections (all selected tracts)

| tract_label | renter_households | size_group | selected_origins | events | predicted_increase_cases_median | actual_increase_cases_median | non_event_slots |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1421.00 | 465.000 | Q1_smallest | 8 | 0 | 0.870 | -0.167 | 8 |
| 1402.00 | 255.000 | Q1_smallest | 4 | 2 | 0.912 | 2.000 | 2 |
| 1411.00 | 200.000 | Q1_smallest | 4 | 0 | 0.457 | 0.500 | 4 |
| 3614.01 | 1264.000 | Q2 | 4 | 1 | 1.707 | 1.000 | 3 |
| 1403.00 | 491.000 | Q1_smallest | 3 | 2 | 0.810 | 2.000 | 1 |
| 1404.00 | 703.000 | Q2 | 3 | 1 | 1.346 | 1.333 | 2 |
| 1420.00 | 1300.000 | Q3 | 3 | 0 | 2.651 | -1.333 | 3 |
| 1422.00 | 736.000 | Q2 | 3 | 0 | 1.150 | 0.000 | 3 |
| 1423.00 | 1629.000 | Q4_largest | 3 | 0 | 2.949 | 0.667 | 3 |
| 1426.04 | 326.000 | Q1_smallest | 3 | 3 | 0.633 | 2.333 | 0 |
| 1406.00 | 1435.000 | Q3 | 2 | 1 | 2.571 | 3.167 | 1 |
| 1407.00 | 1891.000 | Q4_largest | 2 | 0 | 2.851 | 1.333 | 2 |
| 1414.00 | 1187.000 | Q2 | 2 | 0 | 1.764 | -1.833 | 2 |
| 3614.02 | 121.000 | Q1_smallest | 2 | 0 | 0.263 | -0.167 | 2 |
| 1401.02 | 1600.000 | Q3 | 1 | 1 | 2.139 | 5.000 | 0 |
| 1409.00 | 1578.000 | Q3 | 1 | 0 | 2.534 | 0.000 | 1 |
| 1412.00 | 903.000 | Q2 | 1 | 0 | 1.173 | -1.333 | 1 |
| 1424.00 | 1708.000 | Q4_largest | 1 | 0 | 2.608 | -2.667 | 1 |
| 1425.00 | 1367.000 | Q3 | 1 | 0 | 2.863 | -2.000 | 1 |

With fixed renter exposure R, a rate change equals the predicted case change times 1,000/R. A given case change therefore has a larger rate in a smaller tract. The material event, however, requires a case increase of at least max(2, 2R/1000). This arithmetic helps explain why highly ranked rate changes can still fall short of a material count change; it does not prove what causes model errors.

## Previously identified sustained miss: tract 1413.01

| target_month | actual_count | historical_count | regression_count | latest_assumed_available_month | latest_available_cases | regression_increase_rate_rank | regression_increase_count_rank | baseline_increase_rate_rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-05 | 8 | 2.333 | 3.729 | 2026-03 | 1 | 4 | 1 | 6 |
| 2026-06 | 10 | 3.000 | 4.222 | 2026-04 | 4 | 7 | 3 | 15 |
| 2026-07 | 12 | 4.333 | 3.967 | 2026-05 | 8 | 16 | 22 | 19 |

The latest-available column uses the inherited t-2 reporting assumption, not a verified historical release. Compare that column with the frozen reference and target outcomes to separate absent recent information from underpredicted magnitude after information becomes available. These retrospective comparisons do not identify causes or prove that faster data would fix forecasts.

Of 58 known evaluated event onsets, 50 are outside the regression rate-increase top three. Every missed onset and both focus tracts' full evaluated timelines are saved in the new output folder; these two previously identified examples are not representative independent samples.

## Baseline comparison

| target_month | shared_slots | regression_only_events | baseline_only_events |
| --- | --- | --- | --- |
| 2025-03 | 1 | 0 | 1 |
| 2025-04 | 0 | 1 | 0 |
| 2025-05 | 1 | 0 | 0 |
| 2025-06 | 2 | 0 | 0 |
| 2025-07 | 1 | 0 | 0 |
| 2025-08 | 0 | 2 | 0 |
| 2025-09 | 2 | 0 | 1 |
| 2025-10 | 0 | 0 | 0 |
| 2025-11 | 0 | 1 | 1 |
| 2025-12 | 1 | 0 | 0 |
| 2026-02 | 1 | 0 | 1 |
| 2026-03 | 1 | 0 | 1 |
| 2026-05 | 1 | 1 | 1 |
| 2026-06 | 2 | 1 | 0 |
| 2026-07 | 0 | 1 | 0 |
| 2026-08 | 2 | 0 | 0 |
| 2026-09 | 1 | 0 | 0 |

Shared slots measure agreement, while exclusive event totals explain the difference between regression and baseline capture. Agreement and small net differences do not establish forecast superiority.

## Next analysis decision

Keep burden and increase views separate, and display expected case changes beside rate changes and the reference. The present shortlists do not support reliable surge warnings. A later event-probability experiment needs a new specification, chronological validation, calibration checks and explicit review costs; this inspected period cannot be relabeled as an untouched test. More timely distress inputs remain an acquisition question, not data to invent.

Filings are cases, not unique households, completed evictions or homelessness. Fixed ACS denominators, uncertain boundaries, source coverage, assumed reporting lags and revised snapshots remain limitations. No service-need inference or intervention recommendation is supported.

## Reproduction and preservation

Run `.venv/Scripts/python.exe scripts/diagnose_ranking_failures.py` once with an unused destination. The script refuses existing destinations, opens new artifacts in exclusive-create mode, checks original shortlist membership and records source hashes. Results: `output/ranking_failure_diagnostic_v1/`.
