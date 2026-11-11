# Tract errors and missed filing increases

Completed November 10, 2026. **Forecasts were left uncorrected, as requested.** No models were fitted or tuned. The analysis uses the timing-corrected v2 evaluation: March 2025-September 2026, excluding January/April 2026, with 544 tract-month observations per method.

## What the tract-level results show

Regression has lower MAE than the six-month baseline in **9 of 32 tracts**. It is worse in the other 23. Because each tract has one fixed renter denominator, scaling errors from cases to rates does not change which method wins within that tract; the nine-tract result is not two independent confirmations.

The five tracts contributing most to regression rate error account for **33.2%** of total absolute rate error. The largest are:

| Tract | Estimated renter households | Rate MAE | Case-count MAE per month | Denominator MOE >30%? |
|---|---:|---:|---:|---|
| 1402.00 | 255 | 6.189 | 1.578 | No |
| 1403.00 | 491 | 5.197 | 2.551 | No |
| 1411.00 | 200 | 3.977 | 0.795 | Yes |
| 1426.04 | 326 | 3.864 | 1.260 | Yes |
| 3614.02 | 121 | 3.613 | 0.437 | Yes |

For 121 estimated renters, one additional filing changes the rate by roughly 8.3 per 1,000. Large rate errors can therefore coexist with a small number of missed cases. Three flagged denominator-uncertainty tracts account for 16.7% of rate error; this does not mean all their errors are caused by denominator uncertainty.

The count-error ranking differs: tracts **1408.00, 1415.00, 1425.00, 1427.00 and 1426.05** contribute the most absolute case-count error, collectively **24.6%**. Their monthly case MAEs are approximately 3.76, 3.26, 3.09, 2.88 and 2.81. These are a more relevant diagnostic if the planning question concerns case volume rather than rate intensity. They are not automatically outreach priorities.

The biggest improvement over baseline rate MAE occurs in tract 1402.00 (6.189 versus 7.036), despite it remaining the most difficult rate forecast. The largest deterioration is tract 3614.01 (1.417 versus 1.024). A tract can simultaneously be difficult to forecast and benefit from regression relative to a baseline.

## How increases were defined

The reference is the mean of the three latest assumed-available months: target month minus 2, 3 and 4. This is available to the forecast under our lag policy. It is **not** the immediately previous calendar month, which would not yet be available in this setup.

- **Any increase:** observed rate exceeds that reference. A warning occurs if the forecast also exceeds the same reference.
- **Illustrative larger increase:** observed rate rises by at least 2 filings per 1,000 estimated renters **and** observed cases rise by at least 2 above the recent mean. To predict the full increase magnitude under this rule, the forecast must cross both thresholds too.

These thresholds were stated before running these diagnostics but are not partner-approved definitions. They were not selected to maximize a score. All nine combinations of 1/2/4 rate units and 1/2/4 cases are saved as sensitivity results. Events are tract-months, not unique households, and adjacent events need not be independent.

## Direction versus magnitude

There are **210 increases of any size** in 544 tract-months:

| Method | Increases warned about | Increase warnings that were correct | False warnings |
|---|---:|---:|---:|
| Regression | 146/210 (69.5%) | 146/307 (47.6%) | 161 |
| Six-month baseline | 134/210 (63.8%) | 134/258 (51.9%) | 124 |

Regression catches 12 more upward movements, but raises 49 more warnings, including 37 more false warnings. This is a trade-off, not an unqualified improvement. Alert volumes are not matched; these comparisons do not establish that regression would serve a fixed outreach budget better.

There are **73 illustrative larger increases** (13.4% of rows):

- Regression predicts the full threshold magnitude for only **1 of 73**; the baseline does so for **3 of 73**.
- If any upward forecast is accepted as a weak warning of these larger increases, **both methods warn for 45 of 73 (61.6%)**. Those warnings are broad: regression produces 262 warnings without a larger increase; baseline produces 213. Ordinary small increases count as false warnings here because this outcome is specifically the larger-increase definition.
- Ranking rows by predicted change yields average precision **0.180 for regression versus 0.209 for baseline**, against event prevalence 0.134. ROC AUC is 0.564 versus 0.618. These are descriptive rankings of regression outputs, not newly fitted classifiers or validated triage scores.

Thus the very low full-magnitude recall should **not** be described as regression detecting only one increase overall. It means point forecasts rarely rise as sharply as the observed spikes. Both models give some weak directional warnings, with many false positives. Average-error performance alone overstates their readiness as a spike-warning system.

## Examples to inspect

| Tract/month | Observed cases | Increase above available recent mean | Forecast increase above same mean |
|---|---:|---:|---:|
| 1427.00, Feb 2026 | 15 | +10.67 cases | +1.39 cases |
| 1403.00, Dec 2025 | 13 | +9.67 | +0.12 |
| 1416.00, Oct 2025 | 13 | +9.00 | +1.09 |
| 1408.00, Oct 2025 | 15 | +8.67 | +1.12 |
| 1425.00, Jul 2025 | 15 | +8.33 | -0.59 |

These examples were selected because they are the largest missed increases by observed extra case count. They illustrate failures; they are not a representative sample or independent validation. Tract 1427.00 illustrates a directionally correct forecast that substantially underestimates magnitude; 1425.00 illustrates a forecast in the wrong direction. Neither record identifies individual tenants or explains the cause of the increase.

## Interpretation and recommended next analysis

The current point forecasts are much smoother than monthly realized filings. Regression training minimizes squared rate error, and small tract counts can be highly variable. Lagged filings and static area conditions do not directly observe a current arrears shock or a landlord's decision to file. These are plausible explanations for missed spikes, not causal findings from this diagnostic.

Before choosing a more elaborate model, distinguish two goals:

1. **Persistent pressure for monthly/quarterly resource planning:** test how well predictions reflect sustained increases or multi-month totals, with targets and lead times explicitly redefined. This may be more stable than anticipating one-month spikes, but aggregation is not automatically an improvement and must be evaluated separately.
2. **Warning of imminent sharp increases:** secure timely tract-level distress information and consider a separately defined probability-of-increase or predictive-distribution task. A point estimate below a spike threshold does not imply a negligible chance of crossing it. An event classifier would be a new model/target requiring fresh chronological validation, not merely a renamed map.

I recommend next examining **persistence of increases** and whether missed events are isolated spikes or sustained changes. Keep the current uncorrected forecasts and baseline intact; do not use this inspected period to optimize alert thresholds or exclude inconvenient tracts.

## Files and verification

Start with `output/tract_diagnostics/tract_error_patterns.png` and `diagnostic_tract_trajectories.png`. Full tables include tract comparisons, count/rate error concentration, missed-event rows, feature-family detection metrics, threshold sensitivities and ranking diagnostics. Raw observed trajectories include the two months without forecasts; forecast lines have explicit gaps.

Run:

```powershell
.venv/Scripts/python.exe scripts/analyze_tract_errors.py
.venv/Scripts/python.exe scripts/verify_tract_diagnostics.py
```

Checks verify source prediction hashes are unchanged, common evaluation keys, exact threshold arithmetic, event labels shared across methods, confusion-matrix totals and threshold monotonicity. Boundaries, denominator vintages, geocoding deficits, assumed availability and revised-source limitations remain as documented in earlier reports. No operational warning, correction, model refit or service allocation was made.
