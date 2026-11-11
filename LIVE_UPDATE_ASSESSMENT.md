# How live can the eviction-pressure map be?

Assessment: November 10, 2026. Recommendation: **a monthly tract-level forecast, with optional weekly regional economic monitoring**. A daily feed of fresh neighborhood housing distress is not supported by the data secured so far. No refresh automation or publication has been activated.

## Publication frequency is not measurement freshness

We can rerun software every day, but most inputs would be unchanged. The displayed forecast should identify the target month, prediction date, each input's observation period, retrieval date, source update date and whether any source is stale. A new execution timestamp is not evidence of new data.

| Input | Publisher cadence / evidence | Current research assumption | Practical contribution |
|---|---|---|---|
| Tract eviction filings | Eviction Lab advertises monthly updates; our November 10 retrieval still returned a file updated October 10 with partial October | At target-month start use filings through target minus 2 months; no completeness guarantee | Main fresh tract-specific signal. Usually changes monthly if publication arrives; verify each actual release. |
| City unemployment | Monthly LAUS data. BLS schedules October 2026 metro data for December 2; city-specific CT publication/API timing may differ | Use target minus 3 months | Roughly 1-2 months after observation-month end is a reasonable planning estimate, not a city-series service promise. Citywide context cannot directly identify which tract had a job-loss shock. |
| City rent index | Monthly observations; downloaded history ends September 2026. ZORI measures asking-rent conditions, not each sitting tenant's contract rent | Use target minus 2 months | Monthly market context. Exact ZORI publication day/history must be verified; do not apply Zillow's published sales-metric 16th-of-month note to ZORI automatically. |
| State initial/continued claims | Weekly publication, normally Thursday 8:30 AM Eastern, with holiday exceptions and revisions | Week date +14 days; four consecutive valid observations | Potential weekly regional stress signal. State scope cannot localize distress to tracts. Continued claims lag initial claims in reporting; the shared buffer is an assumption. |
| ACS housing conditions | New multiyear estimates released annually; current model is frozen to 2017-2021 estimates | Use only after December 8, 2022 initial release | Background vulnerability, not live distress. We must update/crosswalk more recent vintages before describing an operational map as current. |
| Town initial/continued claims | Our public archive ends June 2022 | Excluded from post-2022 panel | Not a live input as acquired. |
| 211, arrears, notices and support capacity | No usable feed obtained | Excluded | Could improve timeliness/actionability if secured; advertised dashboard freshness is not verified local history. |

Sources: [Eviction Lab update description](https://dev.evictionlab.org/eviction-tracking/), [BLS release schedule](https://www.bls.gov/schedule/news_release/metro.htm), [CTDOL local labor data](https://portal.ct.gov/dolresearch/latest-labor-market-data), [weekly claims publication schedule](https://oui.doleta.gov/unemploy/archive.asp), [Zillow data definitions](https://www.zillow.com/research/data/), [ACS release information](https://www.census.gov/programs-surveys/acs/news/data-releases/2021/release.html).

## Realistic service design

1. **Primary monthly map:** publish a forecast for the coming calendar month only when the specified input cutoffs are met. For a forecast dated the first of month t, the tested setup uses tract filings and city rents from t-2 and unemployment from t-3. At the forecast origin these monthly observations ended roughly one and two months earlier, respectively. This can offer advance warning of the target month's filings, but it is not a direct observation of today's arrears.
2. **Weekly economic watch:** ingest weekly state claims after release and show the latest regional trend separately. Only update model forecasts on this basis if later validation supports such a weekly design. The current selected regression does not use state claims; our monthly experiment does not validate within-month forecast updates.
3. **Annual structural refresh:** update renter denominators and housing conditions after obtaining the new release and resolving geography changes. Keep versioned histories; the latest vintage must not be retroactively treated as known in old forecasts.
4. **Retraining and monitoring:** monthly rolling refits are technically feasible, but must wait for enough sufficiently complete labels. Keep hyperparameters fixed until a scheduled review rather than repeatedly choosing the best result after each month. Weekly retraining is not useful when local labels have not changed.

A daily public-source check could record hashes and source dates to discover new releases; forecast publication should occur only when data or the intended forecast origin has changed. If a required source is late or missing, label the forecast stale, withhold the expanded model, or show a separately validated fallback. Do not silently roll observations forward and label them current.

## What limits the spatial warning signal

Weekly claims and monthly city rent/employment are shared across all 32 tracts. They can alter the predicted level of pressure, but do not measure a new neighborhood-specific event. In the current additive linear models, the direct contribution of each shared city/state feature is identical in rate units across tracts. Within-month changes in neighborhood rankings therefore cannot be justified from those signals alone. Tract history and structural conditions supply the spatial variation.

Filing data also miss some geographic assignments: selected tract totals were about 5.1% below the saved town totals in the audit. The older CTData tract product differs further. Higher-frequency software cannot repair unknown geographic coverage or infer service capacity.

## Current evidence and readiness

The panel experiment in `PANEL_MODEL_RESULTS.md` did not show a consistent improvement over a six-month historical mean. It supports a transparent retrospective research demonstration, not a claim that a live ML alert improves support allocation. A monthly baseline-pressure map may be a useful prototype to review with practitioners, while retaining observed data, forecasts, missingness and limitations visibly.

Before live use: verify actual city/filing release timing and completeness, refresh compatible ACS vintages, snapshot sources prospectively, resolve or bound the geographic discrepancy, and agree with a service partner on an actionable horizon and response capacity. Weekly or daily tract-level early warning would especially benefit from timely aggregate rent arrears, pre-filing notices, or help-seeking by stable geography. Those feeds remain unsecured.

No operational forecast, email, scheduled task, external publication or automated triage was created by this assessment.
