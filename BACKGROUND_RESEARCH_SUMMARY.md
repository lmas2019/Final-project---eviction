# Preliminary background research synthesis

Reviewed November 18, 2026. This is a targeted review of relevant tools, primary research and existing project outputs. It provides a starting literature review for the class project. Further systematic searching may identify additional systems and studies.

## Existing tools and closely related projects

| Project | Existing contribution | Relevance to our proposed pilot |
|---|---|---|
| CTData eviction map | Connecticut filings mapped by ZIP, town and tract with date controls and CSV exports | Local observation layer and a source for coverage checks. https://evictionmap.ctdata.org/ |
| Eviction Lab Eviction Tracking System | Recurring filing observations and methods, including Connecticut data collected by Connecticut Fair Housing Center | Source of aggregate outcome/history data already used locally. https://dev.evictionlab.org/eviction-tracking/connecticut/ |
| Urban Institute ERAP Index | Tract-level housing, household and income context for assistance targeting. December 2025 update uses ACS 2019-2023 and CHAS 2017-2021 | Existing neighborhood-vulnerability comparator and candidate indicator framework. https://www.urban.org/data-tools/mapping-neighborhoods-highest-risk-housing-instability-and-homelessness |
| New America and DataKind FEAT | Processes housing-loss records and creates geographic, temporal and demographic summaries | Established data-cleaning and visualization precedent. Project page labels FEAT a former project, so current support should be checked before reuse. https://www.newamerica.org/projects/foreclosure-and-eviction-analysis-tool/ |
| Penn State and Child Poverty Action Lab MARTIAN | Dallas research forecasting monthly census-tract filings with a neural model using filings, ACS and labor data | Direct precedent for our forecasting task and a source of model/code comparisons. https://www.ijcai.org/proceedings/2022/0719.pdf |
| Connecticut 211 Counts | Request categories displayed by ZIP or region, with provider documentation describing data as recent as yesterday | Potential dynamic distress context and an existing needs-monitoring interface. https://uwc.211ct.org/professionals/reports/ |

The proposed contribution is local integration and evaluation. We want to test whether changing help-seeking/economic signals improve timely New Haven filing-pressure and emerging-increase forecasts, then present the evidence in a form professionals can review. Claims of originality should acknowledge the Dallas forecasting work and existing vulnerability maps. This search did not establish an independently validated New Haven system combining all of these functions.

## Where the project starts

Our initial analysis already has a 32-tract New Haven filing panel, compatible geometry, frozen renter-household denominators, ACS structural candidates, monthly economic context, reproducible OLS/ridge comparisons, a logistic event classifier, retrospective maps and error/ranking diagnostics. Four ZIP 06716 count reports for June-September 2026 are acquired and validated. See DATA_ACCESS_AUDIT.md, MODEL_PANEL_NOTES.md, STRUCTURAL_CONTEXT_ACQUISITION.md and output/211_collector/zip06716_trial_summary.json.

The remaining work includes relevant-ZIP 211 coverage and a longer history, geography alignment, publication-date and completeness evidence, prespecified feature comparisons, stable explanations and a practitioner-reviewed filing-pressure interface. Existing maps provide a starting demonstration. The resident-facing resource-guide prototype serves a distinct audience and has its own development plan. The registered December 2026-May 2027 prospective evaluation supplies a future evaluation framework, with issuance depending on complete dated inputs.

## Resources to explore

1. Eviction Lab, CTData and Connecticut Fair Housing Center for filing scope, revisions, geography, reporting delays and source reconciliation.
2. Census ACS for poverty, education, employment, tenure and rent burden. Five-year tract estimates provide annually refreshed structural context. Retain MOEs and publication vintages. https://www.census.gov/programs-surveys/acs/guidance/estimates.html
3. United Way of Connecticut and 211 Counts for monthly rent, utility and landlord-tenant help-seeking, category definitions, geography and extraction options. The provider directory APIs already examined expose a different data product from the request history we need.
4. BLS and Connecticut Department of Labor for unemployment, claims and dated employer notices, plus existing rental-market series for affordability changes.
5. New Haven housing/code activity, DSS benefit enrollment and potential aggregate provider arrears or pre-filing notice data. Review coverage and selection into programs before testing.
6. Local housing-support organizations and legal-aid practitioners for useful review cadence, capacity, indicator interpretation and feasibility of aggregate leading-indicator feeds. Provider location alone cannot measure service capacity.

Existing source leads and acquisition status are in INDICATOR_RESEARCH.md, INDICATOR_ACQUISITION_RESULTS.md and NEW_HAVEN_HOUSING_SUPPORT_DIRECTORY.md.

## Relevant literature and what it contributes

### Tract forecasting

Tabar and colleagues' IJCAI 2022 MARTIAN study uses Dallas filings, ACS and labor data. It reports approximately 5% lower average RMSE than its best comparator and Spearman correlation 0.685. Its comparison includes ridge, support-vector methods, random forests and boosting. Its data, target scale and geographic sample differ from ours, so its numerical scores provide context rather than a directly transferable target. https://www.ijcai.org/proceedings/2022/0719.pdf

### Property and landlord information

The 2024 preprint Beyond Eviction Prediction studies St. Louis property-level filing classification. Neighborhood and owner attributes improve discrimination, with full-feature ROC AUC values around 0.88-0.92 across reported tests. Outreach results are simulated. This motivates testing richer indicators and evaluating the decision workflow alongside prediction scores. https://arxiv.org/html/2401.16440v1

### 211 help-seeking as an indicator

Washington University's research group reported a ZIP-level correlation of 0.92 between rent-help requests and filings in St. Louis, with weekly correlation 0.61 during its COVID-period study. A Milwaukee analysis described a two-week lag from increased requests to filings around the moratorium transition. These are descriptive research-group analyses. Their settings and geographic allocation choices warrant caution when applying the findings to a New Haven forecasting design. https://hcrl.wustl.edu/preventing-eviction-the-st-louis-case-for-starting-with-211/ and https://hcrl.wustl.edu/items/2-1-1-rent-requests-rise-with-milwaukee-eviction-filings/

### Timing of support

A 2026 Journal of Urban Economics study by Alexander, Freedman and Pierce uses Franklin County administrative data and variation in processing times to estimate the effects of assistance delays. The published abstract reports that each extra week increases the probability of a filing within 12 months by 19-29%. This is a relative increase. It motivates timely support and explicit attention to processing delays in available provider data. https://www.sciencedirect.com/science/article/pii/S0094119026000628

Taken together, the studies support attention to housing affordability, income shocks, landlord behavior and help-seeking. They also use different units and outcomes. A monthly filing forecast, property classifier, vulnerability index and intervention-effect estimate answer different questions. Evidence that assistance timing matters still leaves the incremental predictive value of our proposed inputs to be tested locally.

## Benchmarks and preliminary local findings

The forecasting benchmarks are latest available filing rate, trailing three- and six-month means and the same month in the previous year. OLS and ridge are our initial learned comparisons. Event prediction also uses pooled and tract-shrunk historical event probabilities. Urban's ERAP Index could support a geographic prioritization comparison after geographic/vintage checks.

Our timing-corrected retrospective evaluation covers 544 tract-months across 32 tracts and 17 origins from March 2025 through September 2026. OLS rate MAE is 2.147 versus 2.099 for the six-month baseline. Units are filings per 1,000 fixed renter households. The model's added value remains an empirical question. See output/panel_experiment_v2/evaluation_metrics.csv.

For increase probabilities, logistic regression Brier is 0.1150 versus 0.1165 for the pooled historical baseline. The regression rate-increase top-three list captures 11 of 73 defined events, versus 10 for the corresponding six-month-baseline ranking. Existing outcomes were already inspected and historical source availability is partly assumed. See EVENT_PROBABILITY_RESULTS_V1.md and PLANNING_RANKINGS_RESULTS.md.

Future comparisons should report common-row rate/count errors, emerging-event precision and recall, calibration, lead time, small-tract performance and shortlist repetition. Use chronological validation, explicit as-of inputs and prospective outcomes when available. Published performance figures from other cities require matched targets, horizons, samples and metrics before direct comparison.
