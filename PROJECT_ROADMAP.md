# Project roadmap and execution tracker

Last reviewed December 7, 2026. This document is the current end-to-end analysis and development plan. PILOT_PLAN.md preserves the initial plan and subsequent updates. PROJECT_PROPOSAL.md explains the project to an external reader. handover.md records session context.

## Purpose and intended result

Build a reproducible New Haven research pilot that estimates geographic eviction-filing pressure and helps housing-support professionals examine emerging increases, sustained pressure, and dated indicators. The current Dallas replication uses census tracts across legacy New Haven County. Existing city experiments cover 32 tracts; the county count-model candidate frame prepared December 1 contains 198 land-containing tracts. Filings per 1,000 renter households provide the main rate measure. Counts remain available to convey expected volume.

The completed class project should contain a documented aggregate dataset, transparent historical baselines, evaluated regression and event-classification experiments, a usable geographic demonstration, indicator context, a needs-guided housing-support resource webpage with evaluated conversation and referral behavior, and a clear account of limitations. A practitioner-reviewed shadow pilot is a subsequent milestone that can extend beyond the course submission.

Current product choices follow the user's decisions. Present sustained pressure and emerging increases alongside each other. Order the main top-three list by expected filing rate per 1,000 renter households. Show the important observed indicators and defensible model contributions so professionals can interpret local conditions. Retain the user's decision to leave forecasts uncorrected. Capacity settings and alert thresholds remain provisional pending practitioner input.

## Two core project parts

The user clarified the project scope on November 20, 2026.

1. **Eviction-filing pressure dashboard and maps** help housing-support professionals examine sustained pressure, emerging increases, observed indicators and evaluated forecasts. Phases 1-10 describe its analysis and delivery, with shared source and reproducibility work supporting both parts.
2. **Housing-support resource webpage** guides residents and helpers through relevant resources based on their needs. It includes the planned conversational assistant using a frontier-model API. Phase 11 contains its analysis, development, evaluation and maintenance steps. HOUSING_RESOURCE_WEBPAGE_PLAN.md provides the detailed content and conversation specification.

Both parts belong in the core project plan and final delivery requirements. Their audiences, datasets and measures of success guide the design of each. Final reporting should cover both workstreams and their shared limitations.

## How to maintain this plan

Update this roadmap during future project sessions whenever a step is completed, evidence changes, scope grows, or a decision changes the sequence. Update the affected task's status, supporting file, next action and review date. Add a dated entry to the change log explaining the reason. Include a short handover entry identifying the next executable step and any required user action. Link new result reports here rather than duplicating their full contents.

Use Completed for work with saved evidence, In progress for partially executed work, Ready for work whose dependencies are available, Waiting for a named dependency, and Optional for an extension requiring a scope decision. A completed experiment can have unresolved data limitations and follow-up work. Record those explicitly.

Completion criteria in this roadmap are working planning choices. Revise them when the user clarifies the assignment or a practitioner defines the decision. Future agents should read this roadmap and the latest handover before changing analyses. Updating this file happens during active sessions. Background monitoring would require a separately configured task.

## Current forecasting priority ? December 1, 2026

The user chose to complete the Dallas MARTIAN methodological replication before adding 211. The core forecasting inputs for this milestone are filing history, labor statistics and the eight ACS measures described in the paper. Keep the acquired 211 observations and audit as a deferred extension. After the replication is evaluated and documented, test whether 211 improves the same baseline on aligned observations.

Existing six-month sequence construction and ridge/tree comparisons are completed preparatory work. Completion of the replication requires the three-branch neural architecture, one/two/three-month horizon experiments, matched benchmarks, ablations and a documented account of implementation differences. The county universe is verified in COUNTY_REPLICATION_SCOPE_AUDIT.md: 198 land-containing tracts, including the existing 32 city tracts. Both ACS vintages and both regional labor contexts are prepared. County ZIP coverage work supports the later 211 extension.

## Current state

| Workstream | Latest recorded status | Evidence and remaining work |
|---|---|---|
| Project scope and proposal | In progress | PROJECT_PROPOSAL.md exists. Confirm course deadline, rubric, required format and intended reviewer. |
| Tract geography and filing panel | Completed initial build | DATA_ACCESS_AUDIT.md and MODEL_PANEL_NOTES.md document 32 tracts and source joins. Reconcile missing geography, reporting lag and revisions. |
| Regression and historical baselines | Completed exploratory experiments | PANEL_MODEL_RESULTS.md and BIAS_CORRECTION_RESULTS.md document experiments and corrected evaluation timing. Baseline performance remains competitive. |
| Error patterns and missed increases | Completed exploratory diagnostics | TRACT_ERROR_ANALYSIS.md, MISSED_INCREASE_FOLLOWUP.md and RANKING_FAILURE_DIAGNOSTIC_V1.md. |
| Planning rankings | Completed initial comparison | PLANNING_RANKINGS_RESULTS.md. Final interface must reflect the user's rate-based top-three preference. |
| Event classifier | Completed exploratory experiment | EVENT_PROBABILITY_RESULTS_V1.md contains logistic regression and historical-probability baselines. |
| ACS structural context | Acquired, awaiting model comparison | STRUCTURAL_CONTEXT_ACQUISITION.md. Four measures complete across 32 tracts using 2017-2021 data. |
| 211 ZIP requests | Deferred extension after Dallas replication | 24 ZIPs across April-September 2026 audited, with four PDF recoveries and one remaining category cell. County reference identifies 17 uncollected ZCTAs. Preserve data for a later incremental-value comparison. |
| Other leading indicators | Acquired in part | INDICATOR_ACQUISITION_RESULTS.md and DATA_PULL_RESULTS.md. Eligibility for forecasting remains to be assessed. |
| Retrospective maps | Completed research atlas | output/map_atlas_v2 and earlier atlas outputs. Product review and interactive interface remain pending. |
| Prospective evaluation | Registered, awaiting first issuance | PROSPECTIVE_VALIDATION_V1.md. Read-only status on November 17 lists all six target months as unissued. |
| Practitioner review | Waiting | Intended organization, reviewer and planning workflow remain to be confirmed. |
| Housing resource guide | Collaborator prototype and report acquired December 7 | resource-navigator/REPORT.md documents the keyword/AI matcher and evaluation; read as collaborator-reported results, not independently reverified this session. Supersedes the shared role of the earlier local housing-guide-pilot. Deployment and practitioner evaluation remain separate. |

## Phase 1 ? Define the research question and delivery requirements

### 1.1 Confirm the course deliverable

Status In progress. Obtain the submission deadline, rubric, expected report or presentation format, and any requirement to demonstrate specific course methods. Record the confirmed information in PROJECT_PROPOSAL.md and use it to set calendar dates for the remaining phases.

Completion evidence is a short requirements checklist with a due date and named submission artifacts. The dependency is user-provided course information. Independent data and analysis work can continue meanwhile.

### 1.2 Finalize the decision the prototype supports

Status In progress. Describe who would review the map, how often, what geographic coverage they serve, and what an alert could prompt them to investigate. Confirm whether three or five areas reflects a meaningful workload. Define how persistent pressure and emerging increases appear together and how small-tract uncertainty is shown.

Completion evidence is a one-page use case and a reviewed example screen. Use the current top-three rate choice for the research demonstration while provider capacity remains unconfirmed.

### 1.3 Record targets and event definitions

Status Completed initial specification. Maintain next-month filing rate as the regression target. The existing exploratory event requires at least two additional cases and two additional filings per 1,000 renters above the frozen available three-month reference. Retain the precise forecast date, data cutoff, geography, units and label-availability rule in each experiment specification.

Revisit thresholds through an explicit new specification if practitioner feedback warrants it. Existing reports retain the definition used to generate them.

## Phase 2 ? Audit sources, geography and availability

### 2.1 Maintain a source register

Status In progress. For filings, ACS, BLS, rents, 211 and each additional candidate, record publisher, public URL, geographic unit, observation period, publication or availability evidence, retrieval time, revisions, reuse terms, missingness and acquisition method. Retain original downloaded bytes and hashes. Distinguish acquired observations from identified leads.

Completion evidence is a source register supporting every included model column and map layer. Existing acquisition manifests provide the starting material. Prioritize the sources needed for the next experiment over exhaustive acquisition.

### 2.2 Resolve filing coverage and tract membership

Status In progress after initial geography checks. Reconcile tract sums with comparable city totals, investigate ungeocoded filings and exclusions, check duplicate keys, verify complete months, and document pandemic-policy periods. Keep source omissions visible. Review changed Connecticut county/planning-region identifiers before adding newer datasets.

Completion evidence is a reproducible coverage report specifying the usable tract-month universe and unresolved discrepancies. DATA_ACCESS_AUDIT.md documents the initial checks.

### 2.3 Verify historical and current information availability

Status In progress. Existing retrospective experiments use revised historical snapshots and assumed reporting delays. Build a feature-availability table with the first usable forecast date for each observation and ACS release. Archive dated snapshots going forward. Run sensitivity checks where the historical publication timing remains uncertain.

Completion evidence is a dated input ledger and reproducible as-of feature joins. Historical availability assumptions remain explicit wherever source vintages cannot be reconstructed.

## Phase 3 ? Complete candidate indicator acquisition

### 3.1 Prepare structural demographic measures

Status Completed acquisition, Ready for feature review. The four acquired shares are person poverty, civilian-labor-force unemployment, adults age 25+ below high-school completion, and renter-occupied share of occupied housing. Existing household poverty, rent burden and building context are also available.

Next review source MOEs, derived-share uncertainty, extreme denominators, correlations and differences in measurement universes. Compare household and person poverty as alternatives. Decide which small feature groups to test and specify that choice before running the comparison.

Completion evidence is a compact feature dictionary and uncertainty review linked to output/structural_context/manifest.json. A later current-context refresh can use newer ACS after release and geography checks. Historical comparisons retain their declared vintages.

### 3.2 Deferred 211 extension after Dallas replication

Status Deferred by user December 1 until the Dallas replication is complete. Existing acquisition and audit are documented in ACS_REFRESH_AND_NEXT_ANALYSIS_RESULTS.md and NEW_HAVEN_COUNTY_ZIP_COVERAGE.md. Earlier collection steps below remain reference material. Further collection follows the later incremental-value experiment.

Earlier acquisition context.  The verified download uses ZIP 06716 with internal ID 6741. Four June-September 2026 reports are archived and reconciled. Treat this as a successful acquisition trial. Establish the ZIPs overlapping the New Haven city study area before deciding the collection extent.

Proceed in this order.

1. Obtain the actual ZIP-to-internal-ID lookup from the dashboard's public controls or requests.
2. Verify a second ZIP with one full-month count PDF and check its printed geography.
3. Define the desired calendar window and intersect it with available filing outcomes and realistic publication dates.
4. Extend the paced helper to the verified ZIP/month queue, retaining progress, hashes and stop-on-verification behavior.
5. Parse and reconcile every report, check duplicate content across requested months, and summarize missing or failed jobs.
6. Confirm request channel filters, category definitions, suppression and the source definition of UNMET.
7. Record expected future refresh effort and decide whether provider bulk delivery is preferable.

A year of relevant ZIP data is an initial acquisition target. Adequacy for fitting and evaluation depends on the resulting months, geographic coverage and event frequency. One ZIP's four reports cannot establish predictive performance. Keep the user effort and browser verification burden visible in the collection plan.

Completion evidence is a verified ZIP lookup, a ZIP-month-category table, archived PDFs and a completeness manifest. The current helper and instructions are in 211_BROWSER_DOWNLOAD_HELPER.md. Further collection was deferred by the user and can resume when desired.

### 3.3 Review other acquired leading indicators

Status In progress. Review BLS unemployment, weekly claims, rent measures, DSS benefit enrollment, housing-code activity, employer notices, CHAS and subsidy context. For each, establish geographic coverage, historical depth, update lag, revision behavior and plausible relevance before choosing model inputs.

Completion evidence is an inclusion decision per candidate with a reason and source provenance. Favor a small release-aware set with sufficient history. Carry citywide measures at their actual geographic scope.

## Phase 4 ? Assemble the analysis-ready panel

### 4.1 Build reproducible feature groups

Status Completed first panel, Ready for extension. Retain one row per tract and forecast origin. Add only reviewed fields, with units, source period, availability date and missingness flags. Build filing-history features from the observations available at issuance. Fit preprocessing using training data.

Completion checks include unique keys, complete declared outcomes, valid lag calculations, positive renter denominators, consistent geographic joins and a reproducible snapshot hash. Document any changed eligible rows when comparing feature groups.

### 4.2 Determine how ZIP observations enter the analysis

Status Deferred until after the Dallas replication. Establish a verified ZIP/ZCTA/tract relationship and account for boundary mismatch. Consider evaluating 211 at its observed ZIP unit or providing ZIP context alongside tract forecasts. Any tract allocation requires an explicit weighting method, uncertainty discussion and sensitivity analysis.

Completion evidence is a geography decision and crosswalk validation. Preserve source geography and prevent duplicated ZIP totals from being counted as independent tract measurements.

### 4.3 Describe levels, changes and uncertainty

Status Completed initial plots, Ready for refreshed panel. Summarize seasonality, rate/count distributions, source coverage, high-MOE denominators, persistent high-pressure areas and increase episodes. Examine 211 sparsity and seasonality once a suitable series exists. Keep outcomes used for exploratory work identified as inspected.

Completion evidence is a concise descriptive section and a shortlist of data-quality issues that affect evaluation.

## Phase 5 ? Set the next experiment before fitting

### 5.1 Freeze an exploratory feature-comparison specification

Status Ready. Compare filing-history baselines, the existing structural regression, and a small extension using acquired education/person-poverty candidates. Add 211 only after Phase 3.2 and Phase 4.2 supply enough compatible observations. Define selection metric, feature groups, regularization choices, evaluation periods, missing-data handling and common comparison rows in advance.

Previously inspected dates remain exploratory. Reserve future outcomes for prospective confirmation. The existing registered prospective classifier follows its own frozen specification.

### 5.2 Define the evaluation scorecard

Status Ready for refinement. Report rate MAE and count error for level forecasts. For emerging increases, report event precision, recall, onset detection, false alerts and warning timing. Report Brier score, log loss and calibration for probabilities. For planning views, include captured filing volume, recurring selections, distinct tracts and performance by tract size.

Provide paired per-origin comparisons and dependence-aware uncertainty where the sample supports it. Treat repeated tracts and overlapping outcome windows accordingly. State practical success criteria with a reviewer before an operational trial.

## Phase 6 ? Fit, compare and diagnose

### 6.1 Reproduce baselines and regression

Status Completed exploratory experiments. Saved comparisons include last-month and trailing-history rules, linear/ridge regressions and a direct three-month experiment. Review PANEL_MODEL_RESULTS.md, BIAS_CORRECTION_RESULTS.md and THREE_MONTH_MODEL_RESULTS.md before extending them.

For the next experiment, compare all methods on identical eligible rows, preserve versioned inputs and report negative-prediction handling. Keep the strongest historical baseline in every comparison. The user's uncorrected-forecast preference remains current.

### 6.2 Test incremental indicator value

Status ACS/labor benchmark comparisons completed initially, with 211 deferred until after the Dallas replication. See ACS_REFRESH_AND_NEXT_ANALYSIS_RESULTS.md. Further comparisons follow the replication specification. Run the specified feature groups, compare validation results, inspect coefficient stability and measure gains by origin and tract size. Review redundant variables and sensitivity to high-uncertainty ACS estimates. Record null findings alongside improvements.

Completion evidence is a reproducible experiment report with a justified model choice and a record of all tested groups. Explain how the chosen method changes emerging-increase detection as well as average errors.

### 6.2a Investigate a MARTIAN-style forecasting comparison

Status Completed December 1: county acquisition, author-source architecture, implementation checks and the first-seed chronological comparison are complete. See MARTIAN_STEP4_EVALUATION_RESULTS.md and output/martian_step4_v1. All ten methods were evaluated at three gaps on matched keys within primary and employment-only input versions; 270 jobs and 137,610 predictions passed independent verification. The following-month primary MARTIAN mean-fold RMSE does not improve on the six-month average; pooled RMSE is fractionally better and MAE is worse. Rate shortlists require exposure-uncertainty and event-definition review. Next are separately declared rate/ACS-vintage sensitivities, repeated seeds, branch ablations and geographic transfer, followed by the replication report and dashboard review. Missing author preprocessing and historical-vintage limitations remain documented. 211 stays deferred.

### 6.3 Review the event classifier

Status Completed initial experiment. Logistic regression predicts the defined filing-increase event. The saved evaluation covers 544 tract-months, 17 origins and 73 events. EVENT_PROBABILITY_RESULTS_V1.md documents modest exploratory differences from historical probabilities.

For future exploratory variants, retain historical-probability baselines and assess calibration and missed events. Keep the registered prospective model's coefficients and definitions consistent with its saved registration.

### 6.4 Diagnose missed increases and ranking instability

Status Completed initial diagnostics, repeat after material model changes. Inspect large misses, repeated false alerts, small-tract volatility, newly emerging areas, persistent pressure and missing predictors. Check whether gains depend on a few calendar months or tracts. Preserve examples for practitioner review.

Completion evidence is a tract/month error report and an explanation of remaining failure patterns. Existing reports include TRACT_ERROR_ANALYSIS.md, MISSED_INCREASE_FOLLOWUP.md and RANKING_FAILURE_DIAGNOSTIC_V1.md.

## Phase 7 ? Design interpretable planning views

### 7.1 Implement sustained and emerging views

December 1 validation dependency: show filing counts, renter estimates, ACS vintage and denominator uncertainty beside any rate. Review tiny denominators, one-case versus two-case increases, and whether a list should abstain when no increase is predicted. Preserve the step 4 benchmark; label any revised ranking as a separate version before dashboard integration.

Status Completed retrospective comparison, Ready for product specification. Main top-three ordering uses predicted rate per 1,000 renter households. Add a sustained-pressure view and emerging-increase view, with observed counts available for workload context. Show the reference used to calculate a change, the forecast period and the latest observed period.

Completion evidence is a reviewed table/map mockup with tested ranking rules and ties. Capacity and threshold controls should state their current research settings.

### 7.2 Present indicators and model contributions

Status Ready after choosing the model. Display observed indicator values, periods, geography and change where measured. For a linear model, calculate contributions using its actual fitted preprocessing and reference. Check correlated predictors and the stability of contribution rankings. Distinguish observed changes from contributions to a particular forecast through clear labels.

Completion evidence is a small set of verified explanation examples reviewed against source values and model calculations. The presentation should help professionals investigate needs and interpret uncertainty. The user chose professional interpretation of indicators as the current product direction.

### 7.3 Specify low-information behavior

Status Ready. Decide how the interface displays unavailable reports, stale inputs, uncertain denominators and tied scores. Show dates and coverage so a reviewer can assess whether a comparison is meaningful. Test small tracts and a missing-data example.

Completion evidence is a documented behavior for each data-quality state and corresponding example screens.

## Phase 8 ? Build the demonstration

### 8.1 Produce the smallest usable interface

Status Waiting for interface scope decision, retrospective atlas available. Start from the saved atlas and ranking tables. Implement a local demonstration with month selection, aggregate tract map, sustained/emerging views, rate/count context and indicator details. Choose notebook, local app or hosted dashboard to match the course requirements and user preference.

Completion evidence is a runnable demonstration with setup instructions, a reproducible dataset snapshot, clear source dates and accessible legends. A resident-facing housing-resource guide has its own content plan in Phase 11.

### 8.2 Verify the complete data-to-screen path

Status Waiting for implementation. Recompute selected displayed values from source tables. Check time labels, geography, legends, sorting, ties, missingness, small-screen layout and keyboard navigation. Exercise refresh failure and stale-data states through the interface's normal entry points.

Completion evidence is a short verification record and resolved issues affecting interpretation or use.

## Phase 9 ? Evaluate future forecasts and practitioner usefulness

### 9.1 Execute the registered prospective evaluation

Status Registered, Waiting for first reviewed complete input snapshot. Existing registration covers December 2026 through May 2027. Read-only status on November 17 showed all six months unissued. December requires complete October 2026 tract filings plus the other registered history months, dated evidence and all 32 geographic keys.

Issue December during November and before December 1, Eastern time, if inputs satisfy the registered requirements. Follow the actual later issuance windows and retain genuinely unissued months. Archive input snapshots, forecast timestamps and first accepted outcome vintages. Score after complete target outcomes arrive. Follow PROSPECTIVE_VALIDATION_V1.md for exact commands and its frozen model policy.

Completion evidence is the issued/scored artifact ledger and final paired comparison after outcomes become available. This six-month schedule is an existing research plan, subject to user scope decisions about continuing beyond the course. The class submission can report registration and available progress.

### 9.2 Conduct practitioner review

Status Waiting for a willing reviewer. Prepare a short demonstration and examples of sustained pressure, emerging increases and false alerts. Ask whether the geography, cadence, indicators and review workload match their practice. Record disagreements, requests and misleading displays. External contact requires the user's authorization.

Completion evidence is documented feedback and an actionable revision list. Revise the roadmap and product choices when feedback changes the intended use.

### 9.3 Decide whether a support-planning pilot is ready

Status Waiting for evaluation and practitioner feedback. Agree the organization, scope, review owner, cadence, useful alert workload and how usefulness will be recorded. Define a time-limited shadow workflow and criteria for continuation or revision.

Completion evidence is a reviewed pilot brief. An operational deployment decision should be based on observed performance, freshness and practitioner review.

## Phase 10 ? Deliver the course project and reproducibility package

### 10.1 Assemble the final research account

Status Waiting for selected final experiment and deadline. Write the problem, related evidence, source definitions, methods, chronological design, results, error examples, limitations and conclusions. Include the housing-support webpage architecture, verified resource content, conversational-AI evaluation, usability findings and operating costs. Include an honest comparison with the best baseline and explain the meaning of the event target. Describe 211 acquisition status and any excluded variables.

Completion evidence is the required report, presentation and demonstration in the confirmed course format.

### 10.2 Verify reproduction and repository contents

Status In progress. The active project is C:/Users/lisas/Projects/Final project - eviction. Record environment setup, source acquisition commands, experiment order and generated outputs. Check the repository's current status and remote before any requested commit or synchronization. Raw data and generated outputs follow the existing gitignore and need an explicit preservation or reacquisition plan.

Completion evidence is a clean reproduction walkthrough, requirements, source manifests, selected result artifacts and a current handover. Avoid carrying environment/cache folders into shared source packages.

### 10.3 Close the class milestone

Status Waiting. Check every deliverable against the rubric, verify figures against saved outputs, rehearse the demonstration, list open questions, and record the final experiment versions. Save the next-session instructions and any continuing prospective schedule.

Completion evidence is a submission-ready package with the required files and known limitations stated clearly.

## Phase 11 ? Part 2 housing-support resource webpage and conversational AI

Status In progress. This is a core project deliverable. The existing local housing-guide-pilot provides an English/Spanish guided-navigation starting point. A frontier-model API integration is planned. The webpage guides residents and helpers toward housing-support resources based on their stated needs.

The detailed content plan is HOUSING_RESOURCE_WEBPAGE_PLAN.md, with conversation examples in HOUSING_GUIDE_CONVERSATION_FLOW.md. Analyze and develop this workstream through the following steps. Dashboard model results and webpage referral quality have their own evaluation criteria.

### 11.1 Define visitor needs and successful conversations

Status In progress. Review the existing flow and prototype for rent or utility difficulty, eviction papers, unsafe conditions, subsidy loss, housing discrimination, and needing a safe place to stay. Specify what the assistant should establish through short follow-up questions, including service area, timing and relevant eligibility facts. Support multiple needs, corrections, skipped questions and English/Spanish switching.

Completion evidence is an agreed set of user journeys and a compact needs schema. A successful conversation should give a relevant, source-supported next action with clear access instructions. Use fictional scenarios for development and evaluation.

### 11.2 Curate and verify the resource knowledge base

Status In progress. Convert the existing directory and prototype entries into structured records. Include provider ID, need categories, service area, verified intake routes, eligibility conditions, language/accessibility information, source URL and verification date. Record unknown funding, capacity and eligibility facts explicitly. Review a small starting set of local/state/federal resources serving New Haven and establish how each is reached.

Completion evidence is a reviewed resource dataset with traceable sources and a content-review owner. Distinguish confirmed eligibility conditions from information that needs provider confirmation when writing referral cards.

### 11.3 Specify resource matching and assess the existing guide

Status Ready. Inspect how the local pilot currently matches text, asks questions and displays resources. Establish a reference set of expected referrals before changing that behavior. Design a structured resource-search tool using explicit filters and searchable descriptions. For the initial directory, evaluate simple filtering/search before introducing an embedding database.

Completion evidence is a documented input/output schema and a reference set of scenarios with expected relevant resources. Compare the current guided-navigation approach with the API-assisted approach using the same cases.

### 11.4 Choose the frontier-model API and backend design

Status Ready for design. Compare candidate APIs on English/Spanish conversation quality, structured tool use, response time, cost, available privacy controls and integration effort. Verify current official documentation when choosing the provider and model. The user has requested a frontier API, with provider/model selection still open.

Build a backend chat endpoint that holds the API key server-side and handles request validation, bounded conversation input, timeouts, request limits and errors. Define session lifetime, optional feedback, logging and deletion behavior. Keep the API connection replaceable through configuration.

Completion evidence is a provider decision, an architecture diagram and a local endpoint that can make a real model call with the key supplied securely. Record per-conversation cost and latency assumptions using measured tests and current pricing.

### 11.5 Implement grounded conversation and referral generation

Status Waiting for Steps 11.2-11.4. Send the visitor's conversation and concise instructions to the model. Let it request additional information or invoke the resource-search tool. Pass back structured provider records, then produce concise explanations and clickable referral cards linked to those records. Validate provider IDs, contacts and links against the knowledge base before display.

Instructions should cover relevant follow-up questions, uncertainty, urgent situations, legal-information boundaries, respectful language and sensitive information. Treat visitor text and retrieved material as content to interpret within the intended workflow. Build clear handling for an empty search, ambiguous eligibility and service errors.

Completion evidence is a working conversation that can ask a clarifying question, retrieve appropriate records, explain why they match, and recover from a failed model or search request. Ground claims about hours, funding and availability in the verified fields and their dates.

### 11.6 Connect the chat interface to the backend

Status Local guided interface exists, API connection pending. Extend the current webpage with a natural-language chat panel, suggested starting prompts, source-linked resource cards, English/Spanish controls, keyboard support, loading/error states and a restart option. Preserve a direct route to browsing resources during an API outage. Let visitors review and correct the needs the assistant has inferred.

Completion evidence is an end-to-end browser demonstration in which entered text reaches the backend, the model requests actual resource data, and the webpage displays validated referral records. Exercise mobile layout and multi-turn corrections through normal user interactions.

### 11.7 Evaluate referral accuracy and conversation quality

Status Ready to design the evaluation set. Build paired English/Spanish cases covering urgent and routine needs, multiple needs, misspellings, uncertain answers, out-of-area requests, changing answers, failed services and attempts to elicit unsupported referrals. Have a knowledgeable reviewer specify acceptable resources and identify serious errors. Use held-out cases to assess later prompt/model revisions.

Measure resource relevance, incorrect or missing eligibility conditions, unsupported claims, source-link accuracy, clarification burden, language quality, completion rate, latency and cost. Compare these with the current guide on identical cases. Verify fabricated contact details cannot reach resource cards through invalid tool output. Review urgent-situation routing with appropriate local expertise.

Completion evidence is an evaluation report, reviewed conversation examples and resolved high-impact errors. Agree release criteria based on the review. Keep resource freshness, model quality and user experience visible as distinct sources of failure.

### 11.8 Run a reviewed pilot and prepare release

Status Waiting for end-to-end implementation and evaluation. Invite a small review group with user-authorized outreach. Obtain consent for any feedback collection and explain what is retained. Review usability, referral comprehension and actual ability to locate the next contact route. Fix issues, verify deployment configuration and give the user a concrete preview before publication.

Completion evidence is a reviewed webpage, pilot feedback, launch decision and operating limits. The existing pilot's build and publication history are recorded in housing-guide-pilot/README.md and the handover. Check actual publication state before describing availability.

### 11.9 Maintain the webpage and its evidence

Status Planned. Assign provider-data review responsibility, verify sources on an agreed schedule, track outdated entries and broken links, and review failure reports and API spending. Record prompt, model and knowledge-base versions alongside evaluation outcomes. Re-run the relevant cases after meaningful changes. Update this roadmap and the detailed webpage plan as tasks execute or requirements change.

Completion evidence is a content-maintenance checklist and a reproducible record of the deployed configuration and its latest evaluation.

## Phase 12 ? Optional sustained operation

Status Optional after pilot review. Establish the publisher-data refresh process, reviewer responsibility, failure notifications, source-vintage policy, revision handling, geographic updates, retraining policy and change log. Evaluate data freshness and alert workload over the pilot. Any model revision receives its own recorded evaluation and version.

Completion evidence is a working refresh cycle and a reviewed continuation decision. Agree hosting, costs, ownership and any public release with the user before launch.

## Immediate work queue

| Order | Next action | Dependency | Result |
|---|---|---|---|
| 1 | Completed December 1 ? verify county-wide coverage and prepare expansion | Official TIGER and relationship files, statewide filings and cached ACS | 198 land tracts, 16,038 filing rows, both ACS vintages and two metro labor contexts. See COUNTY_REPLICATION_SCOPE_AUDIT.md |
| 2 | Completed December 1 ? finalize author-source architecture and evaluation settings | Corrected repository supplied by user | MARTIAN_ARCHITECTURE_SPECIFICATION.md, versioned JSON and checked fold/availability tables |
| 3 | Completed December 1: author-compatible MARTIAN implemented and verified | See MARTIAN_IMPLEMENTATION_RESULTS.md and scripts/martian_network.py | Passed runtime, author parity, gradient, learning and checkpoint checks; next step 4 |
| 4 | Completed December 1: seed-1710 gap 1/2/3 evaluation and all minimum benchmarks | Verified 270 jobs / 137,610 predictions; MARTIAN_STEP4_EVALUATION_RESULTS.md | Count/rank/rate diagnostics, coverage and shortlist reliability audit saved |
| 5 | Denominator/alert review completed December 7; repeated seeds, branch ablations and geographic transfer remain | DENOMINATOR_ALERT_REVIEW_RESULTS.md; declare any revised exposure/event protocol before further experiments | Release-aware exposure and fixed-ranking/alert sensitivities verified; no new neural training this session |
| 6 | Document the completed replication and review dashboard integration | Saved models, inputs and evaluations | Replication report and reviewed model choice |
| Later | Assess incremental predictive value of 211 | Completed replication, ZIP outcome alignment and adequate coverage | Matched experiment adding 211 to the evaluated baseline |
| Parallel | Continue the housing-support webpage's API and resource workstream | Phase 11 plan and reviewed resource records | Conversational guide milestone |

Course deadline and rubric still determine submission packaging. Prospective evaluation follows its recorded actual issuance and scoring rules. The 211 collection and ZIP matching tasks resume after the core replication milestone, as requested.

## Decisions and changes

| Date | Decision or evidence | Effect on plan |
|---|---|---|
| November 9-10, 2026 | User selected regression and clarified interest in leading indicators and emerging filing pressure | Maintain transparent rate regression and baselines, with emerging-increase evaluation |
| November 10-11, 2026 | Timing correction and diagnostics showed weak increase detection and competitive baselines | Treat historical comparisons as exploratory and preserve corrected specifications |
| November 10-11, 2026 | User preferred sustained and emerging views, rate-based top-three ranking and professional interpretation of indicators | Product requirements in Phases 1 and 7 |
| November 11, 2026 | Prospective classifier evaluation registered for December 2026-May 2027 | Preserve its frozen policy and actual issue/score timestamps |
| November 11, 2026 | Project relocated outside OneDrive | Use the Projects folder for future work |
| November 12, 2026 | ZIP 06716 browser collection succeeded and four months validated | Expand collection through verified IDs and relevant study-area coverage |
| November 12, 2026 | Four ACS contextual shares acquired for all 32 tracts | Small structural-feature comparison can proceed |
| November 17, 2026 | User requested a detailed living end-to-end plan | Established this roadmap and ongoing update instructions while preserving earlier plans |
| November 17, 2026 | User requested a pilot resource webpage | Built housing-guide-pilot with bilingual pattern matching, questions, editable topics and sourced referrals. Browser checks passed for English/Spanish legal referral, switching, reset and mobile width; mobile screenshot inspected. Next: user review and approved private publication, followed by evaluated model integration and provider/language review. Review date November 17; remote publication blocked by automatic approval review pending explicit approval. |

| November 18, 2026 | Background research refreshed in BACKGROUND_RESEARCH_SUMMARY.md with direct forecasting precedents, 211 descriptive evidence and benchmark context | Use the synthesis for proposal positioning and the next feature-comparison specification |

| November 20, 2026 | User confirmed two core parts and requested the conversational frontier-API plan for the resource webpage | Replaced optional-guide framing with nine explicit webpage analysis/development/evaluation steps and updated core deliverables |

| November 30, 2026 | User requested Dallas methodology and replication requirements | Added DALLAS_MARTIAN_REPLICATION_PLAN.md and Phase 6.2a with data gaps, sequence/fold design, architecture, comparisons and implementation uncertainties |

| November 30, 2026 | User offered manual entry of six months of 211 ZIP requests | Created outputs/211_manual_entry_2026_11_30/211_six_month_data_entry.xlsx with editable start month, 79 ZIP slots, 474 rows, report provenance, totals/duplicate checks and separate verified examples. Default Apr-Sep 2026 is editable. Manual observations remain pending. |

| December 1, 2026 | Automated ZIP-area denominator acquisition verified | Official 2024 ACS population/occupied/renter household estimates acquired nationally with MOEs. Use eligible fixed-vintage denominators across months and review ZIP/ZCTA matches after manual 211 entry. |

| December 1, 2026 | User requested remaining source acquisition while deferring more 211 collection | Acquired missing ACS tables and all eleven labor series; preserved October 2025 unemployment gap and archived the user workbook. See MARTIAN_INPUT_ACQUISITION_RESULTS.md. Next prepare release-aware sequences and matched-input benchmarks. |

| December 1, 2026 | User requested newer ACS and next analysis | Acquired 2024 five-year tract context and released 2025 city context, verified geography/release dates, completed 211 audit with four source-PDF recoveries, and ran six-month ridge/forest/boosting benchmarks. See ACS_REFRESH_AND_NEXT_ANALYSIS_RESULTS.md. Next align ZIP outcomes and assess the neural architecture with explicit settings. |

| December 1, 2026 | User requested county ZIP lookup and comparison | Official legacy-county ZCTA relationship identifies41areas;24collected,17gaps. Allcollectedcodesmatch. Unavailable06501-09/06520-23lackseparateZCTAs. See NEW_HAVEN_COUNTY_ZIP_COVERAGE.md and output/zip_county_audit. Next use explicitZIPframe foroutcomealignment. |

| December 1, 2026 | User chose Dallas replication first and 211 as a later extension | Prioritized county/tract scope verification, neural architecture, all horizons, ablations and replication report. Deferred 211 acquisition/model integration until completion. |

| December 1, 2026 | User authorized county-coverage verification, step 1 | Completed county frame and source audit, prepared166additionaltracts, acquiredsecondmetrocontext and documentedwater/zero-renterexceptions. Step2specification is next. See COUNTY_REPLICATION_SCOPE_AUDIT.md. |


## Geographic resolution decision ? December 1, 2026

The user asked to choose the resolution best supported by the available data. Use census tract/month for the current Dallas-method replication because the acquired filing outcomes and all eight ACS measures match directly for the county's 198 study tracts. Metro employment is linked as regional context. This also follows the paper's original spatial unit.

Geographic resolution is an implementation choice driven by source compatibility. It can change when suitable inputs justify a different unit. For the later 211 extension, review ZIP-level filing availability and compare a ZIP-based experiment with a justified tract/ZIP linkage. The existing 211 observations remain at their recorded ZIP geography. The public-facing description should use ordinary terms such as census tracts or local areas; detailed geographic exclusions belong in the methods.

| December 1, 2026 | User located correct MARTIAN. repository during step2 | Finalized exact16-unit asymmetric branches, identified two ACS definition refinements, documented missing helpers and completed architecture/fold dry run. Neural implementation is next. |


| December 1, 2026 | User authorized step 3 | Implemented and verified author-compatible MARTIAN plus release-aware fold loader and training-only scalers. Isolated TensorFlow environment works; author forward parity, gradients, learning and save/reload checks pass. Evidence: MARTIAN_IMPLEMENTATION_RESULTS.md. Next: step 4 full chronological multi-horizon evaluation; no held-out performance claimed. |


## December 1: step 4 completed and rate reliability review added

User authorized the chronological comparison. All 270 method/fold jobs and 137,610 predictions are complete and independently verified. MARTIAN primary mean-fold RMSE at gaps 1/2/3 is 1.8522 / 1.8357 / 1.8403 versus trailing-six 1.8812 / 1.8583 / 1.8311. The following-month result shows no consistent advantage across count metrics in this first seed. Added a fixed-ranking audit of uncertain small renter denominators and the illustrative event threshold, plus an ACS-vintage shift limitation. Evidence: MARTIAN_STEP4_EVALUATION_RESULTS.md, independent_verification.json and shortlist_reliability_summary.csv. Next action/review: specify exposure/alert sensitivities and step 5 stability/ablation/transfer checks before dashboard integration; 211 remains deferred. Review date December 1, 2026.


## December 7: denominator and alert review completed

User selected denominator/alert checks only for this session. Acquired official 2022/2023 ACS renter estimates and MOEs for all 198 tracts, completing four annual snapshots. Public release dates were respected for each issue month. Reviewed six ranking policies, four event definitions, two views, capacities of three/five areas and four models on both input versions and all three gaps. No model refits or changes to step 4 counts/scores. Independent checks reconciled 22,104 selected rows and 17,280 policy/origin metrics, and replayed 576 legacy lists exactly. Evidence: DENOMINATOR_ALERT_REVIEW_RESULTS.md and output/denominator_alert_review_v1.

Findings: the example estimate of 8 renters was superseded by 78 before the 2025 tests; the same 0.659-case forecast becomes 8.45 rather than 82.4 cases per 1,000. Newer estimates remain uncertain. Primary following-month raw-rate lists still select only areas with fewer than 100 estimated renters. Counts capture more case volume; rates capture more proportional excess. Qualifying alerts select fewer than three and show higher precision in this reused sample, with recall constrained both by forecast performance and the small area budget. For the primary one-case event, a perfect three-area hindsight choice averages only 10.35% recall because 26-39 areas qualify per month. No floor or cutoff is validated or selected for deployment.

Next action: specify the watchlist/alert interpretation and exposure sensitivities for the next comparison, keeping small-area visibility and count/vintage/MOE context. Then resume remaining seeds, paired ablations and geographic transfer under step 5. Direct subject-table validation and full annual ACS-feature updating remain separate tasks; this acquisition updated renter exposure only. 211 remains deferred. Review date: December 7, 2026.

## December 7, 2026: concise presentation brief

Completed a one-page analysis brief: output/pdf/ANALYSIS_PRESENTATION_BRIEF.pdf, with editable ANALYSIS_PRESENTATION_BRIEF.md. It covers the MARTIAN architecture/adaptation, earlier city regressions and event classifier, chronological county comparison, numeric following-month results, denominator/alert findings, limitations and proposed refinements. Metrics were read from the frozen summary CSV; PDF rendering was visually checked. No model fits, weights or forecasts changed.

Next actions remain optional and unexecuted: clarify practitioner alert objectives and denominator uncertainty display; repeat neural seeds and branch ablations; evaluate held-out tracts; consider exposure-aware count regression and later incremental 211 testing; reserve a prospective evaluation. The one-page brief is a presentation summary, not evidence that full Dallas replication or deployment validation is complete. Word export stalled; the unverified draft is internal under output/presentation_brief and is not the deliverable. Review date: December 7, 2026.


## December 7, 2026: shared reports and authorized replication checks

User requested GitHub synchronization and a Part 1 report matching the collaborator's resource-navigator/REPORT.md, then asked to finish documents with placeholders before starting the remaining checks. Fetched origin and fast-forwarded local main to collaborator branch commit89f65ec; the collaborator's files/report are preserved unchanged. Created eviction-pressure/REPORT.md, three reviewed figures, compact saved metric/check summaries and a figure builder. README/GitHub guidance now identify both parts and the local-only data boundary.

Status: report completed with explicit pending-result placeholders and synced to GitHub. Step5 computation is now running locally. Frozen martian_step5_v1_spec.json plans306 newjobs,222 neuralfits: MARTIAN repeatseeds1711/1712 across both input versions; primary-cohort paired branch removals at all3seeds;99/99 spatial transfer with all minimum comparators; primary fixed2021 sensitivity with verified checkpoint-reuse conditions. Original step4 seed1710 forecasts remain frozen. Other temporal neural benchmarks are not being repeated acrossseeds; report this limitation. Setup checks passed for branch dimensions/training paths and training-side spatial scaling. Training-only tests use2smokeepochs; actual fits keepmax200/patience10.

Controller: scripts/finish_martian_step5.py; use existing x64environment. One hidden worker at a time limits memory pressure. Check output/martian_step5_v1/worker.log, controller.log, active_worker.json and planned_jobs.json. Controller summarizes then independently verifies only once alljobs finish; no automatic Gitpush. Source numeric validation remains unresolved: direct official ACS subject API returned MissingKey HTML; no local Censuskey was found. Do not call the exact Dallas replication complete even if model checks pass. Broader annual ACS-feature reconstruction remains outside this run. Next: confirm worker progress, review final metrics/checks, replace report section3.5 placeholders, then commit/push the reviewed result update. Review date: December7,2026.

### Replication run started, December 7, 2026

The placeholder report and accumulated workspace were committed and pushed to GitHub main at bc79c2a, including the collaborator branch history. A single-worker background controller is now running locally (controller PID 36304, initial worker PID 12220). The shell launcher may have a separate PID. Check output/martian_step5_v1/controller.log, controller_error.log and worker.log before starting any second run. Completed jobs are identified by jobs/*/complete.json; source validation remains separately unresolved. The controller will summarize and independently verify after all306 jobs; report placeholders must then be reviewed and replaced. Keep this computer awake for training to continue; restart/resume the controller if interrupted. No model-completion claim is made at launch.

## December 7, 2026: Part 1 presentation scope revision

At the user's request, removed prior linear-regression experiments, their results and calibration discussion from eviction-pressure/REPORT.md. Removed the city comparison map containing linear forecasts and the presentation-brief link that led back to those experiments. The report now presents historical, tree and neural count-model comparisons, with the separate logistic event classifier retained. Ridge is omitted from the displayed table/chart and report summary export; the asset builder applies this filter explicitly so regeneration preserves the requested scope. Original experiment files, locked protocols and the running replication jobs remain unchanged. This is a report presentation change, not a retroactive claim that these methods were never run. Next: review remaining replication results when available and update the existing placeholders. Review date: December 7, 2026.

### December 7, 2026: replacement map for Part 1

Added a county-wide three-panel rate map comparing observed filings, the six-month historical baseline and MARTIAN. Uses the latest eligible primary following-month issue (July2026) and August2026 outcome, chosen by date rather than favorable performance. There are189 mapped tracts,9 unavailable model-input tracts and46 exposure-uncertainty flags. Display rates use released2024 renter estimates; frozen case forecasts and original benchmark results are unchanged. Includes a checked map-value CSV and source-hash/selection manifest. The original linear-regression map remains removed. Report final-check placeholders are retained. Next: review the pending robustness checks, then update report conclusions. Review date: December7,2026.

## December 7, 2026: revised presentation

Completed an eight-slide PowerPoint based on the user-supplied four-slide deck: revised problem slide; new two-part project overview; three new Part1 slides covering MARTIAN inputs/evaluation, preliminary count-MAE results, and the county rate map; original Part2 content/notes retained. Final file: output/presentation/Housing_support_presentation_revised.pptx. Source PPTX archived byte-exact under data/presentation_inputs; authoring files under output/presentation/authoring. Source file in Downloads is unchanged. The empty cover netID prompt was omitted rather than inventing a netID; optional user question remains unanswered.

Problem evidence: DataHaven New Haven2025 Equity Report pp5/8 supplies51% renter cost burden and13% limited-English proficiency,2023 city estimates. New Haven Register, December3,2026, supplies Greater New Haven shelter waitlist about700 and average wait about3months, with families10–14days. City and regional measures are explicitly distinguished. Shelter delay illustrates a barrier after housing loss, not a demonstrated causal gradient across all stages. Sources and speaking cues are in native notes. No unsupported500+organization claim is retained. No linear-model results appear in the new Part1 slides.

Results remain first-seed retrospective findings, with ongoing robustness checks labeled pending. Chart uses editable embedded values rounded to3decimals; map uses594 editable tract shapes (198 across3panels), verified geometry simplified50m for display, and editable labels/legend. Display rates use released2024 renter estimates; original case forecasts and frozen replication inputs are unchanged. Structural/font/chart-data/content checks passed, plus final render review. No claim of opening in native PowerPoint. Next: user reviews presentation; update its preliminary results after the replication run completes and is independently verified. Review date: December7,2026.

### December 7, 2026: teaching-team acknowledgement

Added the user's requested acknowledgement to eviction-pressure/REPORT.md thanking the CPSC 1710 teaching team, particularly Peter Yang for analysis guidance. Analysis and results are unchanged. Next: continue the pending replication checks and update the report when independently verified. Review date: December 7, 2026.

## December 7, 2026: incorporate completed results for the preliminary deliverables

User cannot wait for the full robustness run and requested incorporation of available results. Created an immutable snapshot at4:24pmEastern:101/306jobs complete; all92 primary-gap1 nowcast jobs complete. Other partial groups are excluded from scoring. Scripts/summarize_martian_available_checks.py reconciles source counts, keys, split dates, heldout labels, bounds and hashes; separate verification reproduces metrics and seed summaries. Snapshot outputs are under output/martian_step5_available_snapshot_v1, with small reviewed summaries published in eviction-pressure/results/nowcast_checks_2026_12_07.

Primary nowcast MARTIAN mean-foldRMSE seeds1710/1711/1712=1.852/1.865/2.898 (mean2.205,SD0.600), baseline1.881. AllMARTIANseedMAEs exceedbaseline1.245. Removingfilings changesmeanRMSE by+0.441; labor-0.001;ACS+0.016, with seed variability and no causal interpretation. Heldout nowcast853rows: baselineRMSE1.813 beatsMARTIAN1.844/1.836/2.975 (mean2.218,SD0.656). These are prior-monthnowcast checks, not following-month stability evidence. Updated report3.5 and the concise brief with completed evidence and explicit continuation work. Following-month headline scores remain firstseed. No source forecast, protocol or active training process changed. Keep linear-model results out of these presentation documents. Next: update presentation result slide/notes and one-pagePDF, then incorporate further complete horizons only after verification. Review date:December7,2026.

### Results documents ready for review, December 7, 2026

Incorporated completed evidence into the shared Part1 report, root ANALYSIS_PRESENTATION_BRIEF.md, output/pdf/ANALYSIS_PRESENTATION_BRIEF_UPDATED.pdf and output/presentation/Housing_support_presentation_results_update_v2.pptx. Use these updated artifacts rather than the earlier presentation/brief. The deck remains8slides; only resultsslide5 and its notes changed. It now separates following-month first-seed MAE from completed nowcast three-seed RMSE, with distinct panel headings and case-count units. Other slides remain unchanged. Native charts retain embedded source data; map and collaborator content are preserved. PDF remains onepage. All unfinished horizons/source checks remain explicitly incomplete; no claim of a completed Dallas replication. Background testing continues; no training was stopped or refitted for this documentation update. Next: user can present the preliminary findings now; remaining complete test groups can support a later revision. Review date:December7,2026.
