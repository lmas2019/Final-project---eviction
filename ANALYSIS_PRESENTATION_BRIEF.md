# Eviction forecasting: presentation brief

New Haven pilot | Results available December 7, 2026

**Finding:** simple filing-history averages remain competitive. MARTIAN has not shown a stable forecasting advantage, and hotspot rates depend strongly on renter estimates.

## MARTIAN and evaluation

MARTIAN combines two LSTMs, which learn time patterns in six months of filings and regional labor indicators, with a network processing eight ACS housing/socioeconomic measures. We adapted the Dallas author architecture to New Haven County and reconstructed unavailable preprocessing.

Historical averages, tree models and alternative neural models provide comparators. Training uses earlier data, validation guides tuning/stopping, and later months test predictions chronologically. Reporting delays distinguish prior-month nowcasts from issue-month and following-month forecasts. A separate logistic increase classifier had modest discrimination (AUC 0.60).

## Following-month results: first seed

| Method | Mean-fold RMSE | MAE |
|---|---:|---:|
| Six-month average | 1.831 | 1.205 |
| MARTIAN | 1.840 | 1.267 |
| Gradient boosting | 1.848 | 1.236 |

Errors are filings per tract/month, lower is better. This primary comparison has 1,725 examples and nine issue months. The six-month average has the lowest MAE at all three target gaps. Rankings can change with metric and aggregation.

## Completed nowcast checks

All 92 primary nowcast jobs passed snapshot checks. MARTIAN's three seed RMSEs are 1.852, 1.865 and 2.898, versus baseline 1.881: mean 2.205, SD 0.600. The third initialization performs much worse. These are nowcast results, not completed following-month stability tests.

On 853 held-out tract-months, baseline RMSE 1.813 beats every MARTIAN seed (1.844, 1.836, 2.975). Branch removals show the largest average loss without filing history; contextual inputs offer limited, seed-sensitive incremental benefit. SD describes three runs, not forecast uncertainty.

## Implications and next steps

Keep the baseline as a serious comparator. Show expected cases alongside rates, exposure vintage and uncertainty. Updating one renter estimate changed the same forecast from 82 to 8.5 filings per 1,000 households. A top-three watchlist does not imply three qualifying surges.

Finish remaining horizons and ACS checks as continuation work, then evaluate prospectively with practitioners. Consider 211 only after the core replication milestone. Filings are cases, not households or completed evictions; prevention impact remains untested. Historical revisions, assumed release lags and missing inputs limit the retrospective evidence.

Sources: [Part 1 report](eviction-pressure/REPORT.md), [nowcast snapshot](eviction-pressure/results/nowcast_checks_2026_12_07/), [original comparison](MARTIAN_STEP4_EVALUATION_RESULTS.md), [denominator review](DENOMINATOR_ALERT_REVIEW_RESULTS.md), [MARTIAN code](https://github.com/maryam-tabar/MARTIAN./blob/main/MARTIAN.py).
