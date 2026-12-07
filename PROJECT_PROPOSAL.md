# Anticipating eviction-filing pressure in New Haven

Scope update, November 20, 2026. The project has two core parts. The first is the New Haven eviction-filing pressure dashboard/maps. The second is a housing-support webpage guiding residents and helpers to relevant resources based on their needs, including a planned conversational assistant using a frontier-model API. PROJECT_ROADMAP.md tracks analysis and development for both, with detailed webpage work in Phase 11 and HOUSING_RESOURCE_WEBPAGE_PLAN.md.

Current direction, November 10, 2026: present sustained filing pressure and emerging increases as parallel views. Show dated observed indicators and validated model explanations for professional interpretation, without automated intervention recommendations. See `INDICATOR_ACQUISITION_RESULTS.md` for newly acquired aggregate sources and remaining geography/timing gates; no new feature importance has yet been established.

Working proposal | November 2, 2026 | CPSC 1710: Introduction to AI Applications

Data-access update, November 10, 2026: `DATA_ACCESS_AUDIT.md` documents verified public access and joins for 32 New Haven tracts, monthly filings, ACS renter/housing/economic estimates, and a city-level monthly unemployment series. Earlier proposal-stage access statuses below are historical. Source completeness, reporting delays, the tract/town discrepancy, newer-vintage compatibility, and direct pre-filing distress/service-capacity data remain unresolved. The intended early-warning benefit is a hypothesis to evaluate.

## Summary

This project will investigate whether a regression model can forecast next-month eviction-filing pressure across geographic areas in New Haven using historical filing patterns and, if compatible data is available, area-level housing and economic indicators. The intended output is a small research prototype that compares forecasts with simple historical baselines and presents results in an understandable table, chart, and potentially a map.

The motivating use case is planning supportive outreach: a housing-support organization might use an estimate of future filing pressure to consider where to hold tenant information sessions or investigate rising demand. This is a proposed use case, not a confirmed partner requirement. The pilot will test predictive feasibility; it will not claim to demonstrate reduced eviction or homelessness.

## Problem and motivation

The broader interest behind this project is how housing insecurity can progress into housing loss and homelessness, and where earlier support could help. The supplied brainstorming notes discuss rent unaffordability, financial shocks, eviction proceedings, loss of shared housing, barriers to services, and difficulties maintaining housing after leaving shelter. These are useful research directions, but the notes are AI-generated working material rather than verified evidence.

This pilot focuses on one measurable part of that broader picture: eviction filings. A filing is a recorded legal case, not necessarily a completed eviction, a unique household, or an instance of homelessness. Some households experience housing loss without a filing, and some filings do not result in housing loss. Forecasting filings therefore addresses recorded filing pressure, not the entire homelessness pathway.

The proposed contribution is modest and testable: determine whether a transparent regression model provides more useful forecasts than assuming recent conditions continue.

## Research question and hypothesis

**Primary question:** Can historical eviction filings and compatible area-level indicators improve next-month eviction-filing-rate forecasts in New Haven relative to simple historical baselines?

**Hypothesis:** Recent filing patterns and seasonality will contain predictive information. Housing indicators may add information about persistent differences between areas, but their incremental contribution is uncertain and must be measured.

Two experiments will separate these claims: first use filing history alone, then add housing indicators if available. If the second model performs similarly, the conclusion will be that those indicators did not improve forecasting in this dataset, rather than that housing conditions do not matter.

## Prediction target and geography

The preferred target is **next-month eviction filings per 1,000 renter households** in each area:

`filing_rate(area, month) = 1,000 * filing_count(area, month) / renter_households(area, vintage)`

This is a case-filing rate, not the percentage of households evicted. Repeat cases can contribute multiple filings. Denominator estimates and their uncertainty must be documented; zero or missing renter-household estimates cannot produce valid rates.

The working geographic unit is census tract-month, subject to data inspection. The supplied notes suggest ZIP codes, but postal ZIP codes, Census ZIP Code Tabulation Areas, city boundaries, and neighborhoods are not interchangeable. Census tracts are currently preferred for a consistent data join, not because source compatibility has been established. The final choice must balance coverage, stable boundaries, sufficient observations, and interpretability. Do not identify the city by filtering all of New Haven County.

If rate denominators cannot be obtained reliably, a count-regression version is a documented fallback. That changes the research target and must be reflected in the report. If monthly observations are too sparse, consider quarterly aggregation; this also changes the forecast horizon and must be evaluated explicitly.

## Data plan

Implementation status, November 9, 2026: the table below records the initial proposal-stage status. Public aggregate filing data and candidate boundaries have since been downloaded, and a retrospective city-count linear-regression pilot has been completed. The trailing-three-month baseline outperformed regression on the inspected test period. See `output/PILOT_RESULTS.md` and `handover.md`. Tract compatibility, source completeness and terms, and renter denominators remain unverified; the preferred tract-rate design is still conditional on those checks.

| Component | Purpose | Current status |
|---|---|---|
| Public aggregate eviction filings | Outcomes and lagged predictors | Candidate sources identified; no dataset downloaded or audited |
| Renter-household estimates | Rate denominator | Census ACS is a candidate; table and vintage not selected |
| Rent burden, income, or poverty | Optional area-level predictors | Availability, release dates, and compatible geography unverified |
| Geographic boundaries | City selection and map | Compatible boundary vintage needed |
| Legal representation or service capacity | Optional later exploratory layer | No compatible dataset verified; excluded from core model |

Source leads are [Eviction Lab aggregate data](https://evictionlab.org/eviction-tracking/get-the-data/), [CTData eviction resources](https://www.ctdata.org/evictions), and the [LSC New Haven tracker](https://civilcourtdata.lsc.gov/data/eviction/connecticut/new-haven/). These are discovery leads, not guarantees of accessible, compatible files. See `PILOT_PLAN.md` for prior source findings and limitations.

Before modeling, record source URLs, download dates, terms, revisions, coverage, units, geographic identifiers, missingness, suppression, and reporting delays. Determine whether missing area-month rows mean zero filings or absent reporting. Do not fill gaps with zeros without source support.

Annual or multi-year ACS estimates are slow-changing context, not monthly economic measurements. Historical evaluation must use releases available at each forecast date, or clearly label the analysis as a retrospective experiment using later information. Current revised filing data may also overstate real-time feasibility if historical releases are unavailable.

## Modeling approach

Start with three non-ML benchmarks: next month equals the latest available month; a trailing three-month mean; and the same month last year where sufficient history exists. The availability qualifier matters: if reporting is delayed, the immediately preceding month may not yet be usable.

Fit a small linear regression to the filing rate, using a limited feature set such as the latest available rate, a trailing mean, prior-year rate, and month-of-year indicators. Add a small number of housing indicators in a separate comparison. Fit scaling, missing-value treatment, and any feature selection using training data only. Ridge regression is an optional extension if coefficients are unstable; it is not assumed to have been covered in class.

Linear regression estimates a numeric outcome as a weighted combination of inputs. This connects to the course's linear-model learning concepts while requiring an explanation of continuous targets and regression loss. The syllabus explicitly names a linear classifier, not regression, so regression remains a proposed application rather than a confirmed HW technique.

A linear model can produce negative filing-rate predictions. Report whether this occurs. If nonnegative clipping is used, define the rule using validation data and show its effect; do not silently alter predictions. A Poisson count regression with renter-household exposure is a possible later alternative. Random forests and gradient boosting from the supplied notes are optional extensions, not the initial scope.

## Evaluation

Use chronological training, validation, and final test periods, with the same calendar cutoffs for all areas. Do not randomly split area-month rows. Select exact dates after coverage inspection, then keep the final test period untouched during model selection. Use rolling validation to check whether performance depends on one favorable period.

The primary metric is mean absolute error (MAE) in filings per 1,000 renter households. For example, an MAE of 1 would mean an average absolute error of one filing per 1,000 renter households; this is an explanation of units, not a result. Report RMSE as a secondary measure of large misses, and show error by area and evaluation window. Compare models on identical eligible observations and report missing-target exclusions.

Area-averaged rate error gives small and large areas equal influence. Report renter-household-weighted rate error or count errors alongside it to show the effect of population size. Avoid percentage-error metrics when observed filings are zero. Report absolute baseline differences; relative improvement is undefined when baseline error is zero.

Plots should include actual versus predicted values, errors over time, and selected area trajectories. An optional outreach ranking can compare predicted increases with observed increases, but any capacity threshold must be justified. Ranking performance is not evidence of successful prevention.

## Scope, interpretation, and safeguards

Use aggregate public data and human-reviewed planning outputs. Do not generate individual tenant risk scores or use forecasts for screening, service denial, or automatic allocation of assistance. Show missingness and uncertainty rather than presenting every area as equally well measured.

Model coefficients describe predictive associations, not causes. This project cannot determine which intervention works best, explain why a particular service failed, or estimate the causal effect of legal counsel. Historical filing patterns may reflect structural inequality, court practices, reporting differences, and policy changes as well as household housing pressure.

Legal-service access is a possible future descriptive overlay. Low recorded representation alone does not establish low service capacity or unmet need; recording delays, eligibility, other assistance, and actual demand matter. Longitudinal shelter exits and returns to homelessness require a separate project with appropriate partner data and governance.

## Deliverables and feasibility gates

1. A source register, data dictionary, and documented feasibility audit.
2. An executable analysis with descriptive charts, historical baselines, and one regression model if data permits.
3. A chronological evaluation table and clear account of failures and limitations.
4. A compact results table and optional aggregate map; a dashboard is not required.
5. A short writeup and class presentation explaining the question, learning process, and findings.

If only citywide history is usable, consider a smaller city-level forecasting pilot and explicitly give up neighborhood comparisons. If data cannot support credible forecasting, deliver a descriptive feasibility analysis and explain what would be required next. Neither a high-performance model nor a polished map is guaranteed.

## Course fit and AI acknowledgment

The supplied syllabus values a meaningful real-world problem, a proposal explaining the approach and importance, a clear and honest presentation, and reproducible code plus a short writeup. The user clarified that HW6 is final-project planning. The proposal deadline and detailed HW6 prompt remain unknown.

AI assistance has been used to brainstorm, assess scope, identify source leads, and draft planning documents. Final submissions should credit that assistance according to course requirements. Any required human-only reflection must be written by the student without AI drafting or polishing.

## Evidence still to verify

The pasted notes include local homelessness counts, annual returns to homelessness, statewide shelter-intake percentages, housing-cost changes, supportive-housing estimates, and research findings. Their original citations are incomplete. None is adopted here as an established statistic. Before including them in a submission, locate primary sources and verify year, population, geography, definitions, and study design. A regional list, a single-night count, statewide intake data, and a city estimate cannot be combined into one trend.

## Immediate next step

Obtain and inspect one aggregate monthly filing dataset before building a model or dashboard. Establish usable geography, complete months, reporting latency, and a renter-household denominator. Then finalize the target, forecast timing, and chronological split in the pilot plan.
