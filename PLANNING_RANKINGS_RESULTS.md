# Sustained pressure versus emerging increases

November 10, 2026. **The two views identify different areas, but our existing forecasts remain weak at catching sharp increases.** Count rankings capture more filing volume; rate-increase rankings reach more smaller tracts and capture somewhat more increase events. The evidence supports separate views, not a single automatic priority score or a claim that regression reliably predicts emerging crises.

## What was compared

Rules were recorded in `planning_rankings_spec.json` before this calculation. Existing calendar outcomes and earlier diagnostics were already inspected, so the analysis is exploratory. No model refit, bias correction, threshold optimization or new indicators were used. 211 remains parked.

Used the validation-selected, uncorrected OLS history-plus-structural regression and six-month historical baseline. Compared historical levels, forecast levels, forecast increases and a recent-change rule, each in counts and rates. Fixed shortlists of three or five tracts are illustrative capacity settings, not provider-approved allocations. Additional alert variants select up to that capacity only when predicted changes are positive or meet a material-increase threshold.

Monthly evaluation: **544 tract-month forecasts, 32 tracts and 17 origins, March 2025–September 2026**. January/April 2026 have no saved common forecasts and remain absent. There were 2,043 observed filings across the evaluated rows. Three-month evaluation: **416 forecasts, 32 tracts and 13 origins, May 2025–July 2026**, with complete outcomes through September 2026. Its windows overlap, so pooled case totals are case-window weights, not unique cases.

An increase is measured against the mean of the three latest assumed-available filing months: t-2, t-3 and t-4 at the first day of target month t. The reference is frozen at that origin. Monthly material events require **at least two additional cases AND two additional filings per 1,000 estimated 2021 renter households**. This gives **73 event-months**. The three-month reference and thresholds are multiplied by three: at least six cases and six total-rate units, giving **36 event-windows**. These are illustrative definitions, not standards for when support is warranted.

## Monthly shortlists: three tracts per origin

“Captured” means that observed filings/events fell in the selected tracts. It does not mean services reached people or prevented filings. Precision here is the fraction of shortlist slots containing a defined event, not calibrated forecast confidence.

| Ranking | Actual filing volume captured | Increase events captured | Event precision | Distinct tracts selected |
|---|---:|---:|---:|---:|
| Recent historical case level | 21.7% | 6/73 (8.2%) | 11.8% | 12 |
| Regression: expected case count | **22.3%** | 8/73 (11.0%) | 15.7% | 8 |
| Regression: expected filing rate | 16.4% | 8/73 (11.0%) | 15.7% | 8 |
| Regression: expected increase in cases | 10.0% | 9/73 (12.3%) | 17.6% | 16 |
| Regression: expected increase in rate | 5.6% | **11/73 (15.1%)** | 21.6% | 19 |
| Six-month baseline: expected increase in rate | 7.5% | 10/73 (13.7%) | 19.6% | 21 |
| Recent observed rate change | 7.4% | 5/73 (6.8%) | 9.8% | 19 |

The monthly regression rate-increase shortlist catches only **one more event than the corresponding baseline shortlist**. That is not convincing evidence of general superiority. It misses 62 of 73 events. Rank comparison can be useful without requiring the point forecast to predict the entire increase magnitude, but the result still falls well short of reliable warning.

For comparison, requiring the regression forecast itself to clear the full material-increase threshold produces just **five alerts**, one of which corresponds to an event; 13 of 17 origins have no such alert. Ranking the largest predicted increases and predicting the full event threshold are different tasks. Positive-change-only top-three alerts happen to match the rate-increase shortlist here; there were enough positive predictions at every evaluated origin.

## The repetition and small-tract concern is visible

The top-three expected-count list contains only **eight distinct tracts** over 17 origins. Tract **1415.00 appears in all 17**, 1408.00 in 12 and 1424.00 in 10. This is consistent with a persistent-burden view; it does not establish that these places already receive adequate help.

Defined tract-size groups using the fixed renter denominator, without outcomes: eight tracts per group. The smallest group receives **none of the 51 slots** under expected-count ranking, versus **24 of 51 slots (47.1%)** under rate-increase ranking. Expected-rate-level ranking also reaches smaller areas: 25 of 51 slots. Counts versus rates matter independently of levels versus changes.

Greater small-tract coverage is not proof of better alerts. Tract **1421.00**, with 465 estimated renter households, appears eight times on the rate-increase shortlist, yet none of those selections has a material event. Small predicted case differences can be prominent when expressed per 1,000 renters. Keep counts, rates, magnitude and denominator uncertainty visible together.

## Does increasing capacity to five solve the problem?

| Monthly ranking, five tracts | Filing volume captured | Events captured | Event precision | Distinct tracts |
|---|---:|---:|---:|---:|
| Regression expected count | 30.7% | 9/73 (12.3%) | 10.6% | 13 |
| Regression expected rate | 25.4% | 13/73 (17.8%) | 15.3% | 12 |
| Regression increase in cases | 15.7% | 15/73 (20.5%) | 17.6% | 23 |
| Regression increase in rate | 11.6% | 16/73 (21.9%) | 18.8% | 26 |
| Baseline increase in rate | 14.0% | 13/73 (17.8%) | 15.3% | 27 |

Larger lists capture more increases but still miss most. They also use more review capacity. More geographic turnover is a diagnostic, not an objective by itself.

## Episode onsets and concrete misses

There are **58 evaluated observed event onsets**: event now, but no material event in the immediately preceding calendar month. This uses full observed panel history, including months with no forecast, and each month's original reference. All evaluated predecessors are known. Onsets are bookkeeping episodes, not unique households or verified causes.

- Expected-count top three captures **6/58 onsets (10.3%)**.
- Expected-rate-increase top three captures **8/58 (13.8%)**.
- Expected-rate-increase top five captures **13/58 (22.4%)**.

The previously identified sustained rise in **1413.01 in May–July 2026**, with eight, ten and twelve actual filings, is absent from both regression top-three lists in all three months. The most useful type of sustained emergence is therefore still being missed in this example.

Conversely, high-volume tract **1408.00** appears on the count list during its material events in September, October and December 2025, while the rate-increase list misses those events. Emerging-need attention cannot replace the sustained-pressure view.

Forecasts were issued for the first day of the target month under inherited reporting assumptions. This analysis does not establish a particular number of weeks or months of actionable warning, and it does not reconstruct historical releases. Earlier reporting-delay limitations still apply.

## Three-month totals: a separate planning task

| Ranking, three tracts per origin | Case-window volume captured | Increase windows captured | Event precision |
|---|---:|---:|---:|
| Regression expected count | **23.4%** | 4/36 (11.1%) | 10.3% |
| Regression expected rate | 17.9% | 3/36 (8.3%) | 7.7% |
| Regression increase in cases | 11.5% | 8/36 (22.2%) | 20.5% |
| Regression increase in rate | 6.3% | 7/36 (19.4%) | 17.9% |
| Baseline increase in cases | 13.1% | **9/36 (25.0%)** | 23.1% |
| Baseline increase in rate | 7.5% | 7/36 (19.4%) | 17.9% |

The baseline matches or beats the regression's increase rankings under these definitions. Scaling the threshold by three does not make these events equivalent to monthly spikes or prove three-month persistence: a large total can include one concentrated month.

Using only five non-overlapping windows anchored in May 2025, rate-increase ranking captures **2/14 events for regression versus 3/14 for baseline**. This is a small descriptive sensitivity, not an independent validation sample. Do not compare monthly and three-month percentages as proof that a horizon is universally better.

## Why showing both lists is useful—and its cost

The two regression top-three lists, expected counts and expected rate increases, overlap in **only one tract-origin slot across 17 monthly origins**. Their union averages **5.94 tracts per origin**. The union captures **27.8% of monthly filings and 19/73 events (26.0%)**, but requires almost twice the review capacity of one top-three list. It is not a fair fixed-three competitor or an approved service-allocation rule.

For three-month totals the lists never overlap in the evaluated origins. Their six-tract union captures 29.7% of case-window volume and 11/36 increase windows (30.6%). The separation supports displaying the two questions distinctly; it does not establish which service staffing split is best.

## Robustness and remaining limits

- Removing three high-denominator-uncertainty tracts and recomputing ranks leaves the volume/emergence tradeoff. For monthly top-three rate-increase ranking, regression and baseline both capture **10/67 events**. This is a reranking sensitivity, not a model refit.
- All matched count/rate event thresholds of 1, 2 and 4 per month-equivalent are reported in the output. No threshold was selected for best evaluation performance.
- Fixed shortlists use ascending tract ID to break tied scores, and the output records boundary ties. Some baseline/history/change lists have ties; the main regression lists shown here do not have cutoff ties. Arbitrary tie choices must not be interpreted as evidence of different risk.
- Tract exposure is fixed to 2017–2021 ACS estimates. Source undercoverage, revised snapshots, reporting-delay assumptions and boundary/denominator uncertainty remain inherited limitations.
- More frequent selection does not measure service coverage, more residents helped or causal benefits. Filings are cases, not unique households, completed evictions or homelessness.
- No significance claim, prospective validation, calibrated event probabilities or operational deployment is supported by these already-inspected outcomes.

## Recommended pilot direction

Keep sustained-pressure and emerging-increase views separate, showing counts and rates together and identifying simple-baseline results alongside regression. Treat the increase ranking as an exploratory watchlist for human investigation. Do not present the existing model as a reliable early-warning system yet.

The next analysis should investigate the repeated small predicted increases that rank highly without becoming material events, alongside sustained rises like 1413.01 that remain missed. If we change the learning objective or train an event classifier, record a new specification, select only on chronological validation and preserve the distinction between forecasting filings and measuring underlying need. An untouched prospective period remains important. No bias correction is adopted by this report.

## Files and checks

- Reproduce: `.venv/Scripts/python.exe scripts/compare_planning_rankings.py`
- Independently verify: `.venv/Scripts/python.exe scripts/verify_planning_rankings.py`
- Data and tables: `output/planning_rankings/`, including strategy summaries, per-origin results, all selections, selection frequencies, size-group coverage, threshold/denominator sensitivities, non-overlapping three-month results and overlap/union metrics.
- `checks.json` records input hashes, immutable forecasts, sample sizes and event counts. Independent verifier reconstructed **1,588 nonempty ranked selections** and checked pooled metrics and count/rate units.
- `planning_tradeoffs.png` was visually checked; it compares volume and increase-event capture, not intervention effectiveness.
