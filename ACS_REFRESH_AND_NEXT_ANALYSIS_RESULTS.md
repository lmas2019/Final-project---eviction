# ACS refresh, 211 audit and next-stage forecasting analysis

December 1, 2026. Implements the requested ACS update and the next analysis steps using actual April-September 2026 211 entries and the acquired Dallas-style inputs.

## ACS release verification and acquisition

The 2025 ACS one-year release occurred October 29, 2026. The current 2025 release schedule lists remaining products as forthcoming. Direct official download checks returned 200 for 2025 one-year B25003 and 401 for the corresponding five-year path. As of this review the newest verified accessible tract/ZCTA product is ACS 2020-2024, released January 29, 2026. A single inaccessible URL alone does not establish the status of an entire release, so the release schedule is also retained as supporting evidence.

- https://www.census.gov/programs-surveys/acs/news/data-releases/2025/release-schedule.html
- https://www.census.gov/newsroom/press-kits/2026/acs-1-year-estimates.html
- https://www.census.gov/programs-surveys/acs/news/data-releases/2024/release-schedule.html

Acquired all eight MARTIAN-style ACS count features for the 32 tracts using 2020-2024 data. Source-cell MOEs retained. The renter education categories reconcile to renter households and all eight count columns are complete. New city-level 2025 B25003 tenure and B17001 poverty context are also acquired. Those city figures became available after the 211 observation window, and are ineligible as predictors for simulated April-September issuance dates. The 2024 five-year release was already available for that period.

Connecticut's county-equivalent change alters all 32 GEOIDs from the old county IDs. Verified matching tract codes and all 32 New Haven town members against the official Census 2022 subdivision/tract relationship file. Additional 2020/2024 generalized-polygon overlap checks range from 95.72% to effectively 100%; three have an overlap below 98%. These cartographic checks are retained as flags. County recoding itself preserves tract boundaries according to Census documentation, with generalized map outlines providing approximate geometric confirmation rather than population weights.

https://www.census.gov/geographies/reference-files/2022/geo/relationship-files.html
https://www.govinfo.gov/content/pkg/FR-2022-06-06/html/2022-12063.htm

Sources and extracts are under data/acs_refresh and output/acs_refresh. scripts/refresh_acs_context.py reproduces acquisition. The all-tract renter estimate sum changes from 36,187 in 2017-2021 to 39,217 in 2020-2024. Comparison scores below retain the fixed 2021 denominator to make changes in model error interpretable. ZIP-area 211 rates use the 2024 denominator already acquired.

## 211 workbook audit and preliminary patterns

Original workbook preserved under data/211_manual. Import reads the user's actual revised category headers and raw cell values, bypassing stale completion counters. There are 24 ZIPs and 144 dated rows covering April-September 2026. Original entry has 140 rows with some counts and 139 rows with all 13 categories. Recovered four blank 06716 rows from previously verified June-September PDFs, retaining row-level source links and a separate original-values extract. The derived dataset now has 143 complete rows and one missing category cell, Other for ZIP 06518 in August 2026. Zeros remain observed zeros; that missing cell remains blank. No negative, noninteger or duplicate-key observations found.

All 24 ZIP codes have same-code ZCTA denominator records, while exact geographic correspondence still needs review. Source transcription has only been independently checked where PDFs were already available. The workbook's 13-category sum is computed, with no independent printed selected-total field available for full reconciliation. The reason other ZIP options were unavailable remains unknown.

Across the same 24 ZIPs each month, housing-and-shelter requests are 2,293 in April, 2,442 in May, 2,558 in June, 2,889 in July, 3,116 in August and 3,140 in September. April-September growth is approximately 36.9%. Nineteen ZIPs increase, four decrease and one is unchanged. Among these collected ZIPs, 06513 has the largest absolute increase, 155 to 289. These are descriptive requests in the collected geography. Housing includes shelter requests as well as other needs, and seasonality/reporting changes require review before interpreting the increase as a precursor to filings. Separate rent-assistance counts were excluded from the user's simplified entry sheet.

![Collected housing requests](output/211_manual_analysis/housing_requests_april_september2026.png)

Normalized data, denominators, coverage gaps and trajectories are under output/211_manual_analysis. scripts/analyze_211_manual.py reproduces the import and PDF supplementation. Predictive use of 211 requires aligned ZIP outcomes, source availability and an explicit geographic decision.

## Six-month history model comparison

Saved the experimental specification before fitting. Uses six-month filing histories ending at t-2, six-month metro labor histories ending at t-3, seasonality, prior-year filings and the eight ACS counts. Count target is target-month filings. Monthly expanding fits use training labels assumed available by that origin. Ridge preprocessing is training-only. Hyperparameters fixed in the saved specification, with validation July-December 2024 and evaluation March 2025-September 2026. Features using updated ACS switch only after the January 29, 2026 release. Historical data are revised snapshots and lag schedules remain research assumptions.

The full eleven-labor-feature comparison has 416 evaluation rows across 13 origins. A missing October 2025 metro unemployment value propagates through six-month sequences, excluding January-June 2026. To retain all six user observation months, ran a separately documented sensitivity using the ten complete industry employment series and omitting unemployment. This produces 608 rows and 19 origins, including all April-September 2026. Counts and eligible months differ from our earlier 544-row rate experiment, so its headline scores are a different comparison.

The validation-selected learned model is random forest with fixed 2021 ACS. Updated-ACS random forest ties it during validation because the newer data had yet to be released; a deterministic name tie-break selects the fixed-vintage variant. Count RMSE is the selection criterion. Full settings, model outputs, source hashes and training-date audits are saved under the experiment directories.

### Ten-industry sensitivity, all 19 evaluation origins

| Model | Rows | Count RMSE | Count MAE | Rate MAE | Increase events captured |
|---|---:|---:|---:|---:|---:|
| trailing_mean_6 | 608 | 2.611 | 1.918 | 2.100 | 10/84 |
| ridge_history_acs2021 | 608 | 2.598 | 1.909 | 2.072 | 15/84 |
| forest_all_acs2021 | 608 | 2.657 | 1.938 | 2.087 | 17/84 |
| forest_all_release_aware_acs | 608 | 2.756 | 1.984 | 2.121 | 15/84 |
| boosting_all_release_aware_acs | 608 | 2.671 | 1.967 | 2.187 | 15/84 |

Rate MAE is cases per 1,000 fixed renter households. Increase capture is a top-three rate-increase shortlist against the same available three-month reference. The event requires at least two additional cases and two additional cases per 1,000 renter households. These are exploratory research settings.

The selected forest captures 17 of 84 defined events versus 10 for the six-month baseline, while count RMSE is worse, 2.657 versus 2.611. The ridge history-plus-context model has slightly lower evaluation RMSE, 2.598, but the model-selection rule uses validation. All variants are retained. The updated-ACS forest's aggregate RMSE is 2.756. Updating covariates alone provides no clear forecasting improvement in this run.

![Model comparison](output/martian_employment_only_comparison_v1/count_rmse_comparison.png)

### April-September 2026 only, 192 rows and 33 events

| Model | Rows | Count RMSE | Count MAE | Rate MAE | Increase events captured |
|---|---:|---:|---:|---:|---:|
| trailing_mean_6 | 192 | 2.735 | 1.997 | 2.191 | 2/33 |
| ridge_history_acs2021 | 192 | 2.671 | 1.926 | 2.135 | 4/33 |
| forest_all_acs2021 | 192 | 2.830 | 2.015 | 2.156 | 6/33 |
| forest_all_release_aware_acs | 192 | 2.863 | 2.050 | 2.190 | 6/33 |
| boosting_all_release_aware_acs | 192 | 2.752 | 1.995 | 2.226 | 6/33 |

The selected forest captures six of 33 events versus two for the baseline, with count RMSE 2.830 versus 2.735. The newer-ACS forest also captures six and has RMSE 2.863. These six origins provide a small exploratory comparison. Repeated tracts and months are dependent. These numbers measure filing forecasts without 211 inputs.

## Verification and next work

Verified identical evaluation keys within each comparison, unique predictions, independently reconstructed count RMSE, nonfuture training-label dates, ACS completeness and renter-education sums. Visually inspected both saved figures. Existing registered prospective artifacts and prior experiment results are preserved.

Next assess the ZIP/tract/outcome relationship for 211, investigate source consistency and the outstanding cell, and define a small 211 incremental-feature experiment once aligned outcomes are available. For the Dallas architecture, the dated six-month panel and matched benchmark results now provide the starting inputs for two LSTM branches and an ACS MLP. Set and disclose the unresolved implementation details and use repeated seeds before evaluating that architecture. Geographic transfer and uncertainty checks remain subsequent work. More recent ACS should continue to be evaluated as a dated covariate change, with current descriptive context updated when available.

Reproduce the comparisons with scripts/run_martian_input_comparison.py and its --employment-only sensitivity option. Output directories are output/martian_input_comparison_v1 and output/martian_employment_only_comparison_v1.
