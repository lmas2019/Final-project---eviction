# Denominator and alert review

Completed December 7, 2026. This session covers the denominator and alert checks requested before further neural training. No model was refitted; step 4 forecasts, weights and primary scores are preserved. These are exploratory sensitivities on already examined outcomes, not a new untouched test or a validated resource-allocation policy.

## Main findings

- **The exposure benchmark was stale.** For the example tract, an estimate of 78 renters was already published before the 2025 issue months. Using it instead of 8 reduces the displayed rate by about 90%, with exactly the same case forecast. The newer estimate still has a wide margin of error: 59, or about 76% of its point estimate.
- **Newer denominators help, but concentration remains.** In the primary following-month MARTIAN check, old-rate top-three lists capture 0.17% of observed positive case excess; released-rate lists capture 0.46%. Proportional-excess capture changes from 1.67% to 3.59%. All released-rate top-three selections still have fewer than 100 estimated renters. This does not establish that small areas should be excluded.
- **Counts and rates answer different planning questions.** Count-priority lists capture 6.33% of case excess, versus 0.46% for released rates, but proportional-excess capture is 2.21% versus 3.59%. These are descriptive tradeoffs on reused outcomes, not evidence for automatically replacing the user's rate priority with a count list.
- **A ranking is not a prediction of three qualifying surges.** Requiring at least one expected excess case and two per 1,000 selects 2.00 areas per issue month on average, with no selections in 3/9 months. For the illustrative one-case observed event, aggregate precision changes from 11.11% for forced lists to 33.33%; mean event recall is 2.16%. With three slots, even perfect hindsight selection could cover only 10.35% on average because 26-39 areas qualify per month. Expected-count cutoffs are not calibrated event probabilities or validated need definitions.

![Case-volume versus proportional-pressure tradeoff](output/denominator_alert_review_v1/capture_tradeoff.png)

The figure fixes the model, forecast dates and capacity at three areas and changes only the priority rule. Both axes are retrospective capture measures; there is no established policy winner. Exposure floors are sensitivity scores, not literal risk rates.

## What was checked

Four methods (MARTIAN, six-month average, random forest and histogram gradient boosting), both input versions, all three target gaps, sustained-level and emerging-increase views, and capacities of three/five areas. Each policy comparison uses the same positive-exposure cohort within an issue month. Actual cases remain single-month counts. Increase means excess above the frozen latest available three-month mean; that mean can end several months before the target.

## Updated exposure data

Acquired official 2022 and 2023 ACS B25003 renter estimates and 90% margins of error for all 198 study tracts. Combined with the preserved 2021/2024 snapshots, this supplies four annual published snapshots, not monthly household counts. The 2023 snapshot was published December 12, 2024; use it for May 2025-January 2026 issue dates. The 2024 snapshot was published January 29, 2026; first use it at the February 2026 issue date. The 2022 snapshot was published December 7, 2023 and is retained for context.

Official release schedules: [2022](https://www.census.gov/programs-surveys/acs/news/data-releases/2022/release-schedule.html), [2023](https://www.census.gov/programs-surveys/acs/news/data-releases/2023/release-schedule.html), [2024](https://www.census.gov/programs-surveys/acs/news/data-releases/2024/release-schedule.html). Downloads, retrieval times and SHA256 hashes are under data/denominator_review; selected estimates are in renter_estimates_2021_2024.csv.

Example tract 09009180602:

| Survey period | Renter estimate | MOE90 | Public release |
| --- | --- | --- | --- |
| 2017-2021 | 8 | 16 | 2022-12-08 |
| 2018-2022 | 76 | 58 | 2023-12-07 |
| 2019-2023 | 78 | 59 | 2024-12-12 |
| 2020-2024 | 122 | 76 | 2026-01-29 |

Its May 2025 MARTIAN nowcast of 0.659 cases converts to roughly 82.4 cases per 1,000 using the frozen older estimate of 8, but about 8.45 using the already-published estimate of 78. The target had one filing. A one-case excess fails the original two-case event rule even though it can matter locally. The annual estimates use overlapping five-year survey windows; differences are not a demonstrated annual population-growth series. MOEs belong to the renter estimates, not the model forecasts. These are current downloads of historical vintages; post-release corrections have not been reconstructed, so they do not guarantee the exact bytes visible at a historical issue date.

## Ranking sensitivity: following-month primary forecast

Every row below selects exactly three candidates, without changing predicted case counts. Capture percentages are mean shares of observed positive case excess and positive rate excess across the nine primary issue months. They represent different planning goals: absolute case volume and proportional pressure. Rates use the released ACS estimate as a proxy, not a known actual household count.

| Ranking policy | Excess cases captured % | Excess rate captured % | Selected <100 renters % | Recall: >=1 excess case and >=2/1,000 | Recall: >=2 excess cases and >=2/1,000 |
| --- | --- | --- | --- | --- | --- |
| count_priority | 6.331 | 2.212 | 0.000 | 0.024 | 0.043 |
| fixed2021_rate | 0.166 | 1.667 | 100.000 | 0.004 | 0.000 |
| released_floor100 | 0.767 | 4.350 | 88.889 | 0.014 | 0.015 |
| released_floor250 | 1.148 | 2.981 | 14.815 | 0.022 | 0.016 |
| released_rate | 0.457 | 3.587 | 100.000 | 0.011 | 0.007 |
| released_upper_exposure | 0.347 | 2.760 | 100.000 | 0.008 | 0.007 |

fixed2021_rate reproduces the old exposure rule on the shared comparison cohort. released_rate uses the estimate published by the issue date. released_upper_exposure divides by estimate+MOE: this is a conservative exposure scenario, not a confidence bound for risk. released_floor100/250 use artificial exposure floors and are priority-score sensitivities, not literal filing rates or validated minimum-area rules. count_priority ranks raw expected excess cases instead of a rate. No small area is permanently removed by an exposure floor.

## Ranking versus qualifying alerts

Forced top-three lists always fill capacity, including when forecasts do not meet an alert threshold. The alternatives below allow fewer than three: positive expected excess; or at least one/two expected excess cases AND two per 1,000 using released exposure. Point forecasts are expected counts, not event probabilities. These cutoffs are illustrations, not evidence that a person or area needs no help when below a cutoff.

| Selection rule | Mean areas selected | Months with no selections | One-case event recall | Two-case event recall | One-case event precision |
| --- | --- | --- | --- | --- | --- |
| forced_k | 3.000 | 0 | 0.011 | 0.007 | 0.111 |
| positive_excess | 3.000 | 0 | 0.011 | 0.007 | 0.111 |
| predicted_1case_rate2 | 2.000 | 3 | 0.022 | 0.011 | 0.333 |
| predicted_2case_rate2 | 1.556 | 3 | 0.018 | 0.022 | 0.357 |

Recall and precision are fractions from 0 to 1 (0.01 means 1%). Precision concerns selected areas with an observed qualifying increase, not count accuracy or individual eviction probability. Recall is averaged over origins with qualifying observed events, including zero recall when no area was selected. Aggregate precision counts all selected areas; it is undefined when there are no selections. Four observed-event definitions (one/two excess cases, with/without a two-per-1,000 requirement) are saved. Do not judge warning usefulness solely from the earlier two-case threshold or select a preferred cutoff by maximizing these reused test scores.

## Coverage, interpretation and next decisions

Paired comparisons require positive old and released renter estimates and available MOEs for all policies, including count_priority. Excluded rate rows retain actual and predicted counts in excluded_rate_rows.csv and in the frozen source. This common-cohort restriction is for comparison fairness; a missing/zero exposure is not zero housing need. cohort_coverage.csv reports every affected issue month and horizon. Feature-missing tracts already absent from step 4 are not restored by changing the rate denominator.

The review separates stale exposure, uncertain small-area estimates, the count-versus-proportion objective, and the forced-list/event-definition mismatch. It does not establish intervention effects, household eviction probabilities or the best professional allocation rule. No source forecast, model weight or benchmark score was corrected, and 211 remains deferred.

Before using alerts, decide which planning quantities should be visible together: expected case count, rate with its denominator/vintage/uncertainty, baseline, and expected change. Preserve small-area visibility with uncertainty context rather than silently labeling missing or imprecise rates as low need. Treat any floor or threshold as a declared sensitivity until the intended outreach goal is agreed. Further neural seeds/ablations/transfer were deferred at the user's request for this session.

Reproduce in order with scripts/acquire_denominator_history.py, scripts/review_denominators_alerts.py, scripts/enrich_denominator_review.py and scripts/verify_denominator_review.py in the existing ARM64 .venv. Scope/settings are frozen in denominator_alert_review_v1_spec.json. Outputs under output/denominator_alert_review_v1 include policy_summary.csv, origin_policy_metrics.csv, selected_top3_context.csv, cohort_coverage.csv, excluded_rate_rows.csv and checks.json. The old rate shortlist is independently replayed 576 times; the original prediction file hash is checked unchanged.
