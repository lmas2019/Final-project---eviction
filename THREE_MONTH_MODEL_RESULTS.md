# Three-month total filing-pressure experiment

Completed November 10, 2026. **The direct regression has a small advantage on average tract filing-rate error, but not a consistent advantage across planning objectives or evaluation windows.** No bias correction was applied.

## What changed, precisely

This is a separate prediction task. At the first day of month t, predict the **sum of actual filing cases in months t, t+1 and t+2**. Divide that total by the fixed ACS renter estimate to express it per 1,000 estimated 2021 renter households.

For example, a May 1 forecast predicts the actual **May + June + July total**. It is not a prediction of a past average, and it does not replace monthly actuals in the previous experiment. The regression is fitted directly to three-month totals using inputs available at the May origin. We do not sum later monthly forecasts issued in June/July, since those would use information not available on May 1.

The six-month historical baseline averages the six latest assumed-available filing months, then multiplies by three to forecast the coming three-month total. Other baselines multiply the latest month or trailing three-month mean by three, or use the same three calendar months last year.

## Timing and evaluation

The specification was recorded in `three_month_experiment_spec.json` before fitting this horizon. Data and earlier calendar outcomes have already been inspected, so this remains an exploratory follow-up rather than a new untouched test.

- Training origins start January 2023. Training windows expand monthly; scaling is fitted on training inputs only.
- A label for January-March is assumed available May 1: the final outcome month plus the existing two-month filing-availability offset. Thus a three-month label becomes available at origin **t+4**, not t+2. Slower sensitivity uses t+5.
- Validation origins are July-December 2024. Their outcomes extend through February 2025; full validation is assumed available April 1, or May 1 under slower assumptions.
- Evaluation starts May 2025 and ends July 2026, the last origin with all three observed months available through September 2026.
- January/April 2026 are excluded as forecast origins because required inputs are missing. Their observed filings can still contribute to another origin's complete three-month outcome. Missing predictors and missing outcomes are different conditions.
- Every retained method is scored on the same **416 forecasts: 32 tracts x 13 origins**. August/September 2026 origins are not scored because their later outcome months are unavailable.

OLS and standardized ridge regression use the previously declared four feature groups: history; added structural housing conditions; added city economic/rent indicators; added state claims. Ridge penalties are chosen from 0.1, 1, 10 and 100 using validation only. Negative outputs are clipped to zero under the predeclared nonnegative rule, with raw metrics retained. No residual-based calibration is used.

## Results

Validation selected the six-month historical baseline and **OLS with history plus structural conditions** (severe rent burden, household poverty and rental-building size). Their validation total-rate MAEs were 3.844 and 3.605 respectively.

| Evaluation measure | Six-month baseline | Selected regression |
|---|---:|---:|
| MAE of three-month total rate per 1,000 estimated renters | 4.270 | **4.178** |
| RMSE of three-month total rate | 6.340 | **5.758** |
| MAE of total cases per tract/window | **3.916** | 4.010 |
| Renter-weighted rate MAE | **3.463** | 3.546 |
| Average signed total-rate error | +0.330 | +0.703 |

Regression improves primary rate MAE by about **2.2%** and RMSE by about 9.2%. It performs worse on case-count error and population-weighted error, and has more positive average error. Equal weighting of tract rates and predicting service case volume are different objectives; it is not accurate to call it the better model for every support-planning use.

Regression has lower rate MAE for **7 of 13 origins** and **15 of 32 tracts**. Most of the aggregate MAE advantage comes from the final July-September 2026 window. Leaving that origin out reduces the mean advantage from 0.092 to about 0.011 rate units. The average rate difference remains slightly favorable when any one origin is removed, but its size is sensitive to the sampled period.

The three-month outcomes overlap. A case in July can contribute to May-July, June-August and July-September outcomes. These rows are not independent events, and outcome totals should not be summed across overlapping forecasts to estimate unique cases.

## Sensitivities

| Check | Baseline rate MAE | Regression rate MAE | Interpretation |
|---|---:|---:|---|
| Five non-overlapping windows, anchored May 2025 | **4.555** | 4.596 | Small baseline advantage; only five time windows |
| Exclude three uncertain-denominator tracts and refit | 3.986 | **3.909** | Small regression rate advantage persists; count MAE remains worse |
| Additional month of reporting delay, matched 352 rows | 4.294 | **4.103** | Regression rate advantage; case-count errors almost identical (4.024 versus 4.026) |

Sensitivity hyperparameters were locked to the primary validation choices. Non-overlapping origins are May/August/November 2025 and February/May 2026. This is a descriptive sensitivity, not a large independent validation study. No row-level significance test or strong superiority claim is justified.

Dividing total MAE by three gives a per-month-equivalent number, but it does **not** make this task directly comparable with original monthly prediction errors. Averaging a multi-month outcome smooths variation and changes the target. The meaningful comparison is regression versus baselines for the same horizon and keys.

## What this means for the project

The three-month-total task is plausible for planning outreach staffing or community information sessions, because its outcome is cumulative filing pressure. It does not solve imminent household eviction warning, identify unmet legal need, or establish that assistance reduces eviction.

The evidence supports keeping **both a transparent baseline and a simple structural regression** in the research prototype. It does not yet support replacing the baseline outright. Adding the secured broad economic/claims variables did not produce a clear additional advantage. The most substantive next improvement remains timely distress data and prospective source/forecast collection, not an unlimited search for model complexity on this same history.

Before product decisions, settle whether the intended service needs case-volume forecasts, rate-intensity comparisons, or warnings of emerging surges. Current results differ across those objectives. A practitioner review of a three-month planning view could clarify that choice; no partner outreach or operational map was created here.

## Files and checks

Results are in `output/three_month_experiment/`: candidate panels, validation/evaluation predictions and metrics, model selection, training-label audit, non-overlap and reporting-delay/denominator sensitivities, per-tract/window errors and influence diagnostics. See `three_month_comparison.png` for the chart.

```powershell
.venv/Scripts/python.exe scripts/run_three_month_experiment.py
.venv/Scripts/python.exe scripts/verify_three_month_experiment.py
.venv/Scripts/python.exe scripts/summarize_three_month_influence.py
```

Independent checks recomputed every selected-model target from the three underlying observed months; verified t+4 availability, training/selection dates, common keys, non-overlap spacing, incomplete-window exclusion, rate/count arithmetic and validation-only model selection. Checks passed and the chart was visually inspected. Original monthly results and uncorrected forecasts remain unchanged. Geocoding deficits, old renter denominators, uncertain publication timing and revised snapshots remain limitations.
