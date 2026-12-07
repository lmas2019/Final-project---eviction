# New Haven eviction-support planning pilot

Current end-to-end plan and execution tracker, reviewed November 17, 2026, is [PROJECT_ROADMAP.md](PROJECT_ROADMAP.md). It covers analysis, data acquisition, development, evaluation and delivery. Earlier planning notes below preserve project history.


Three-month horizon update, November 10, 2026: see `THREE_MONTH_MODEL_RESULTS.md`. A separate direct total-pressure regression has been tested with t+4 label availability. Its small equal-tract rate MAE advantage does not persist for case-count error or the five non-overlapping windows. Monthly forecasts remain uncorrected; neither horizon is validated for automated triage.

Current correction, November 10, 2026: `BIAS_CORRECTION_RESULTS.md` supersedes v1 evaluation summaries below. Validation-selection timing is fixed in v2 by starting evaluation March 2025. Exploratory median-based calibration improves MAE slightly but can increase underprediction on average; no correction is deployed. Current uncalibrated maps are in `output/map_atlas_v2/`.

Map update, November 10, 2026: `output/map_atlas/ATLAS.md` indexes a completed local retrospective comparison atlas across 19 evaluation months, with a September 2026 rate/count comparison. These are historical research figures using saved predictions; no live forecast or support allocation has been deployed.

Current indicator update, November 10, 2026: see `INDICATOR_ACQUISITION_RESULTS.md`. New public aggregate LCI city/district activity, DSS city benefit enrollment, four ACS context tables, older HUD CHAS/subsidy context and an employer-notice inventory are acquired. They are not yet validated forecasting inputs. User now wants observed important indicators and validated model explanations for professionals to interpret, without automated intervention recommendations. This supersedes earlier response-suggestion proposals.

Model update, November 10, 2026: tract OLS/ridge experiments are complete; see `PANEL_MODEL_RESULTS.md`. The six-month baseline slightly outperforms the validation-selected regression on primary evaluation MAE; sensitivity ordering varies. `LIVE_UPDATE_ASSESSMENT.md` recommends monthly map updates with optional weekly regional monitoring. Results remain exploratory, not an operational triage validation.

Data-access update, November 10, 2026: see `DATA_ACCESS_AUDIT.md`. Official geometry, denominators, and housing indicators now join across 32 New Haven tracts, with 2,592 observed tract-month filing records. Public-data research is feasible, subject to reconciliation and reporting-delay checks. A monthly city unemployment series is accessible; direct tract-level early distress and service-capacity feeds remain unsecured. This supersedes older access-status statements below.

Update, November 9, 2026: the user selected regression and clarified that HW6 is final-project planning. See `PROJECT_PROPOSAL.md` for the fuller current specification: filing rate per 1,000 renter households, initially modeled with linear regression. A city-count fallback has been implemented; tract-rate analysis remains conditional on the data audit. See `handover.md` for session status.

Pilot implementation update: public data has now been downloaded and a smaller citywide count-regression experiment runs successfully. See `output/PILOT_RESULTS.md` and `README.md`. Test MAE was 20.77 filings for regression versus 18.87 for the trailing-three-month baseline. Tract membership, denominators, source terms, and reporting completeness still need verification; no tract-level rates or operational forecasts exist yet. This supersedes the earlier implementation-status sentence above.

## Review of the idea

The public-service question is compelling: where could limited housing and legal support reach more renters? The proposed descriptive map is a feasible starting point. The machine-learning component needs a narrower outcome and a realistic test of whether it adds value.

The original proposal combines two different tasks: forecasting future filing pressure and measuring legal-support gaps. A filing record alone cannot establish unmet legal need, actual eviction, or later homelessness. Counsel recorded after a filing also cannot be used to forecast that filing before it occurs. Multiple interacting indicators make ML plausible, but do not establish that it will outperform a simple historical baseline.

Recommended research question: **Can a model using information available at the end of each month improve next-month eviction-filing forecasts across New Haven census tracts compared with simple historical baselines?**

Secondary question, conditional on suitable data: **Where do high filing rates coincide with low observed representation or limited measured service capacity?** Describe this as a potential mismatch requiring partner interpretation, not a verified estimate of unmet need.

## Pilot choices

| Element | Proposed starting point |
|---|---|
| Intended user | A housing-support or legal-aid planner; partner not yet confirmed |
| Decision | Where to consider additional community outreach or investigate demand |
| Unit | Census tract-month within the City of New Haven, after coverage verification |
| Outcome | Preferred: next-month filings per 1,000 renter households; current fallback: citywide filing counts |
| Inputs | Lagged filings, trailing trends, seasonality, and lagged/publicly available ACS housing indicators |
| Baselines | Last month, trailing mean, and same month last year where history permits |
| Initial model | Small linear regression on rates after denominator verification; city-count linear regression already implemented |
| Optional model | Poisson count regression with renter-household exposure; further complexity only if data and validation justify it |
| Output | Reproducible analysis, retrospective evaluation, and an aggregate planning map |

A small city's tract panel may have too few independent observations for a complex model. Repeated months do not make tracts independent. If necessary, test quarterly aggregation or train on a broader Connecticut panel with New Haven results reported separately; document the scope change and test geographic transfer. If adequate history or geographic coverage is unavailable, deliver a descriptive feasibility pilot.

## Source shortlist and verification status

Sources located on November 2, 2026. Public aggregate filing files and candidate boundaries have been downloaded and initial schemas checked (see `README.md` and `output/audit.json`). Reuse terms, reporting completeness, boundary compatibility, and renter denominators remain unresolved. The source notes below retain the initial discovery context.

1. [Eviction Lab aggregate downloads](https://evictionlab.org/eviction-tracking/get-the-data/): the indexed download table lists monthly Connecticut data at census-tract level and a 2017–2019 baseline. It warns that missing or incorrect geography can undercount tract totals. The download page returned HTTP 403 during direct inspection, so the CSV and its date range have not been inspected.
2. [CTData eviction resources](https://www.ctdata.org/evictions) and [2024 report](https://www.ctdata.org/evictions-report-2024): local descriptive context and potential routes to underlying data. The report describes 2017–2023 filings. Verify downloadable fields and reuse terms before selecting it as a source.
3. [LSC New Haven tracker](https://civilcourtdata.lsc.gov/data/eviction/connecticut/new-haven/): potential aggregate cross-check. Confirm that its geographic unit matches the city before comparing totals.
4. [Connecticut 2024 right-to-counsel evaluation](https://portal.ct.gov/datapolicy/-/media/datapolicy/arpa/connecticut-eviction-right-to-counsel-annual-independent-evaluation-2024.pdf): context on representation measurement; it notes that court dockets can record representation after the filing month. Do not assume report-level summaries provide a usable tract-month dataset.
5. Proposed source to investigate: Census ACS five-year renter-household, rent-burden, and poverty estimates, with margins of error and release dates. Exact tables and vintages are not yet selected.

## Four-week working plan

### Week 1: establish feasibility
- Download one public aggregate filing source and retain its metadata.
- Inspect geography, earliest/latest complete months, missing values, duplicates, suppression, and revisions. A missing row is not automatically zero.
- Verify New Haven city boundaries and tract vintage. Do not use a New Haven County filter as a city filter.
- Select compatible renter-household denominators; record publication dates for historical forecasting.
- Produce a data dictionary and a descriptive plot of monthly totals and tract rates.
- Gate: proceed to forecasting only if history, completeness, and geography support a credible chronological holdout. A working target is at least three years, but coverage and policy shifts matter more than a fixed cutoff.

### Week 2: build the descriptive prototype
- Map filing counts and rates separately; show missingness and denominator limitations.
- Compare candidate outreach rankings by counts versus rates. A small tract with a high rate may represent fewer cases than a large tract with a moderate rate.
- Draft a representation-data request: geography, observation period, numerator, eligible-case denominator, recording lag, suppression, and permissible uses.
- Prepare a short partner interview guide. No outreach has been sent or authorized.

### Week 3: evaluate forecasting
- Set aside the most recent complete period as an untouched test set; choose validation windows before tuning.
- Build lag features using only prior observations. Account for reporting delay and ACS release timing.
- Evaluate baselines and the simple model with rolling chronological validation.
- Report MAE, appropriate count deviance, errors by tract, and variation across evaluation windows. Keep the final test set out of model selection.
- Test whether apparent gains survive policy-period changes and exclusion of unstable/missing geographies.
- Gate: keep ML only if gains are consistent and practically meaningful. A defensible finding that baselines perform best is a successful project result.

### Week 4: pilot review
- Assemble the map, methods, source register, evaluation table, and limitations.
- Ask a willing partner to interpret selected geographic patterns and identify misleading cases.
- If a partner agrees, propose a short shadow pilot: record how forecasts would inform planning before using them to change services.
- Measure usefulness, data freshness, workload, and disagreements with practitioner judgment. Evaluate eviction-prevention impact only in a separately designed study.

## Brainstorming options

| Direction | Value | Dependency |
|---|---|---|
| Filing-pressure atlas | Smallest useful deliverable; reveals geographic patterns | Aggregate filings and denominators |
| Filing forecast | Clear ML target and honest baseline comparison | Enough reliable monthly history |
| Representation mismatch overlay | Closest to the original service-gap idea | Compatible representation data and careful lag handling |
| Outreach planning comparison | Compare counts, rates, and forecasts at a fixed capacity | Partner-defined decision and outreach capacity |

Recommended sequence: atlas, then forecast, then representation overlay if data permits. Build a notebook and static maps before investing in a dashboard.

## Partner interview prompts

- What planning decision could a monthly geographic estimate change?
- Is the service focused on pre-filing prevention, representation after filing, or both?
- What limits service delivery: awareness, eligibility, staffing, intake, timing, or geography?
- What aggregate data exists, and when is it reliable enough to use?
- What would make a map misleading or harmful? What evidence would make this pilot useful?

## Definition of a successful class pilot

A documented dataset, one clear prediction task or an evidence-based feasibility finding, transparent baselines, an honest chronological evaluation, interpretable aggregate outputs, and explicit limits. A claim that the project prevents homelessness is outside what this pilot can demonstrate.

## Decisions still needed

Course deadline and rubric; required ML methods; preferred Python/R workflow; existing community contacts; and whether the deliverable is a notebook, report, or demonstration. Until clarified, assume a four-week Python notebook pilot using public aggregate data.

## Current product/evaluation direction — November 10, 2026

The user has agreed to two parallel planning views: sustained filing pressure and emerging increases, rather than a single top-three allocation list. A third support-evidence view should suggest response options only when independent relevant local indicators support them. See `SUPPORT_NEEDS_INDICATOR_REVIEW.md` for the indicator audit, evidence gates and next ranking-analysis design. This updates the earlier MAE-centered success definition: evaluate alert precision/recall, missed onsets, case burden captured, warning timing and coverage of smaller tracts alongside count/rate accuracy. Operational capacity and alert thresholds remain unconfirmed. No bias correction or automatic allocation adopted.



## Planning-ranking comparison completed - November 10, 2026

See PLANNING_RANKINGS_RESULTS.md and planning_rankings_spec.json. Separate count-burden and rate-increase lists identify different tracts. Monthly top-three regression count ranking captures22.3% observed volume versus5.6% for rate-increase ranking; event recall is11.0% versus15.1%. Baseline increase ranking remains competitive, and most events/onsets are missed. Three-month results do not establish regression superiority. Treat outputs as exploratory watchlists, not validated allocation or early-warning rules. Existing forecasts unchanged;211 parked.


## November 12 structural context follow-up

All four 211-style contextual measures now available for 32 pilot tracts using historical 2017-2021 ACS. See STRUCTURAL_CONTEXT_ACQUISITION.md. Next prespecify a small education/person-poverty feature comparison, review source MOEs and publication dates, and keep current-map vintage refresh separate from historical model inputs. No refit authorized or performed in this sourcing step.
