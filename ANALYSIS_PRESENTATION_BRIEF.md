# Eviction forecasting: presentation brief

New Haven pilot | December 7, 2026

## Purpose

Anticipate filing pressure and emerging increases to inform housing-support planning. Greater model complexity did not consistently improve on simple historical averages.

## MARTIAN primer

MARTIAN is a Dallas research model for monthly filing counts. Two LSTMs (neural networks that learn time patterns) process six months of filings and labor indicators; another network processes eight ACS housing/socioeconomic measures. Their outputs combine into one count forecast. We implemented its 16-unit LSTMs, reconstructing unavailable preprocessing; this is a methodological adaptation, not an exact Dallas reproduction.

## Other analyses and evaluation

County tests compared historical baselines, ridge regression, random forest, gradient boosting, a flat neural network, a single LSTM and MARTIAN. Earlier 32-tract city experiments tested OLS/ridge monthly rates and three-month totals: gains were small and inconsistent. A logistic increase classifier had modest discrimination (AUC 0.60; chance ranking is 0.50).

Training used past data; validation guided tuning/stopping; later months tested forecasts chronologically. The county primary test covered nine issue months within May 2025-July 2026; an employment-only sensitivity covered 15. Reporting lags produce three targets: prior-month nowcast, issue month and following month.

## Key results

| Following-month forecast | Mean-fold RMSE | MAE |
|---|---:|---:|
| Six-month average | 1.831 | 1.205 |
| MARTIAN | 1.840 | 1.267 |
| Gradient boosting | 1.848 | 1.236 |

Errors are filings per tract/month; lower is better. MAE is average absolute error; RMSE penalizes large misses more. The six-month average had the lowest MAE at all three targets. Boosting led mean-fold RMSE for the nowcast and issue month. Pooled RMSE slightly favored MARTIAN for the following month: rankings depend on the metric.

Rate/alert review: one forecast changed from 82 to 8.5 filings per 1,000 renter households when a newer published renter estimate replaced an older one. Updated rate rankings still concentrated on very small areas. A top-three watchlist does not imply three qualifying surges.

## Conclusions and refinements

Priorities: show counts, rates and denominator uncertainty together; define alert targets with practitioners. Repeat neural seeds, remove input branches in turn, and test held-out tracts. Then test exposure-aware count regression and fresher distress signals (211), followed by a genuinely prospective evaluation.

Limits: retrospective, single-seed neural comparison; missing inputs, assumed publication lags and reconstructed preprocessing. Filings are cases, not unique households or completed evictions. Prevention impact remains untested.

Sources: [MARTIAN author code](https://github.com/maryam-tabar/MARTIAN./blob/main/MARTIAN.py); [county evaluation](MARTIAN_STEP4_EVALUATION_RESULTS.md); [three-month analysis](THREE_MONTH_MODEL_RESULTS.md); [event classifier](EVENT_PROBABILITY_RESULTS_V1.md); [rate/alert review](DENOMINATOR_ALERT_REVIEW_RESULTS.md).
