# What happened after the missed increases?

November 10, 2026. Forecasts remain **uncorrected**. This is a descriptive follow-up of existing results, with no model refit, new predictors, or threshold optimization.

## Reference and scope

We retained the illustrative larger-increase definition: at least two additional filing cases **and** two additional filings per 1,000 estimated renter households above the three-month mean available at the original forecast date (months t-2/t-3/t-4).

For each event-month, that reference is frozen. We ask whether each of the next two observed calendar months still clears the **same** threshold. Otherwise a moving reference could hide persistence by rising with the event. A later month below this threshold is not necessarily a return to the previous average, an end to housing distress, or evidence that no support is needed.

There were 73 observed larger event-months across the 544 common evaluation rows. Regression did not predict the full threshold magnitude for 72 of them. This does not mean it gave no directional warning: only 28 of the 73 had no upward regression forecast at all. Repeated events and overlapping follow-up windows are not independent households or crises.

## Persistence of the missed larger events

| Following two months | Missed event-months |
|---|---:|
| Neither meets the original larger-increase threshold | 52 |
| Only the first meets it | 11 |
| Only the second meets it | 5 |
| Both meet it | 1 |
| Follow-up incomplete at the September 2026 cutoff | 3 |

Among the 69 with complete follow-up, approximately **75%** do not meet the larger-increase threshold in either following month. Only one remains above it for both months. This supports distinguishing short threshold excursions from sustained rises, rather than treating all monthly misses as the same failure.

The three censored cases are not classified as resolved or isolated. They lack one or both later observations. Missing forecasts in January/April 2026 also remain missing even where raw observed counts are available.

## Avoiding repeated counting of one rise

Observed event-months were grouped into consecutive threshold episodes using the full panel history, including months without forecasts. This grouping uses each month's original available reference, so it is a separate bookkeeping definition from the frozen-reference persistence test. It cannot identify individual tenants or unique underlying causes.

The 73 evaluated event-months represent 60 observed threshold episodes. Of the regression's missed event-months, **57 are observed episode onsets** with an available evaluation forecast. Among 54 such onsets with complete follow-up: 42 clear the threshold in neither later month, nine in the first only, two in the second only, and one in both. Three onsets have incomplete follow-up. The same broad conclusion survives excluding repeated later event-months. Episodes beginning in months without common forecasts are not claimed to have been evaluated at their onset.

## Concrete examples

| Tract and original month | Original cases | Following month | Second following month | Interpretation under the frozen threshold |
|---|---:|---:|---:|---|
| 1427.00, February 2026 | 15 | 3 | 5 | Neither following month clears the threshold |
| 1408.00, September 2025 | 14 | 15 | 7 | Continues for one month |
| 1408.00, October 2025 | 15 | 7 | 17 | Falls below the threshold, then recurs |
| 1413.01, May 2026 | 8 | 10 | 12 | Sustained rise across all three months |

Examples are selected by the largest missed case jump within each follow-up category; they are illustrative, not representative independent samples. The two 1408.00 rows overlap. The sustained May event in 1413.01 had a pre-event reference of about 2.33 cases; regression predicted about 3.73 rather than the observed eight. June and July forecasts remained near four cases as observed filings rose to ten and twelve. That is a meaningful failure to investigate, even though sustained examples are uncommon under this definition.

## Was the model merely late?

For **17 missed-event windows**, pressure remained above the original threshold in at least one later month for which a saved forecast exists. In those windows:

- A later regression forecast crossed the full original threshold in **2 of 17**.
- A later regression forecast rose above the original reference by any amount in **14 of 17**.

This means later forecasts often indicated some continuing pressure while still understating its magnitude. It is not evidence of a causal response to the event: with our delay assumption, the next-month forecast cannot yet use the event month's outcome, whereas the second-next-month forecast may. Windows overlap, so these are not independently caught episodes. Future forecasts or observations outside the available data are never treated as failures or warnings by default.

As a reporting-gap diagnostic, the immediately preceding calendar month's actual cases already exceeded the same frozen threshold in **17 of the 72 missed event-months**. That preceding month's data were not assumed available at the original forecast origin. Reporting delay may therefore constrain some warnings, but does not explain every miss or remove the need for better predictors. The original filing-vintage and coverage caveats still apply.

## Implication for the project

The secured public data give smoother estimates of area pressure than of sharp monthly surges. This analysis does not establish that spikes are unimportant, preventable, random, or impossible to forecast. A one-month increase can still affect many households; property-level batching, payment shocks and data issues cannot be distinguished from aggregate counts alone.

The next well-defined experiment should separate:

1. **Forecasting the next three months' total filing pressure**, which may suit outreach staffing or community information sessions. This requires a newly defined outcome and delayed label availability; it is not an average substituted for the existing monthly actuals.
2. **Predicting the probability of a sharp increase**, which requires an explicit event outcome, probability validation and an agreed alert cost/capacity, preferably with timely arrears or help-seeking inputs. Current point forecasts are not event probabilities.

I recommend declaring a three-month-total regression comparison as the next research experiment, while keeping imminent-spike warning as a separate, more data-dependent objective. Do not infer that aggregation will improve performance before testing it, and do not retrofit alert thresholds to this inspected period.

## Outputs and checks

See `output/missed_increase_followup/missed_increase_persistence.png` and `followup_examples.png`. Saved tables include event-level frozen references, future observed cases and forecasts, censoring, episode starts and late-warning availability. The source prediction hash is unchanged.

```powershell
.venv/Scripts/python.exe scripts/analyze_missed_increase_persistence.py
.venv/Scripts/python.exe scripts/verify_missed_increase_followup.py
```

Checks independently recompute threshold classifications, calendar offsets, censoring and episode-onset uniqueness; absent forecasts are not coded as warnings. No correction, support decision, source refresh or model fitting was performed.
