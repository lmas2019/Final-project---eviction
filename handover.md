# Session handover

## Latest request: reports, sync and replication checks


## December 7, 2026: shared reports and authorized replication checks

User requested GitHub synchronization and a Part 1 report matching the collaborator's resource-navigator/REPORT.md, then asked to finish documents with placeholders before starting the remaining checks. Fetched origin and fast-forwarded local main to collaborator branch commit89f65ec; the collaborator's files/report are preserved unchanged. Created eviction-pressure/REPORT.md, three reviewed figures, compact saved metric/check summaries and a figure builder. README/GitHub guidance now identify both parts and the local-only data boundary.

Status: report completed with explicit pending-result placeholders and synced to GitHub. Step5 computation is now running locally. Frozen martian_step5_v1_spec.json plans306 newjobs,222 neuralfits: MARTIAN repeatseeds1711/1712 across both input versions; primary-cohort paired branch removals at all3seeds;99/99 spatial transfer with all minimum comparators; primary fixed2021 sensitivity with verified checkpoint-reuse conditions. Original step4 seed1710 forecasts remain frozen. Other temporal neural benchmarks are not being repeated acrossseeds; report this limitation. Setup checks passed for branch dimensions/training paths and training-side spatial scaling. Training-only tests use2smokeepochs; actual fits keepmax200/patience10.

Controller: scripts/finish_martian_step5.py; use existing x64environment. One hidden worker at a time limits memory pressure. Check output/martian_step5_v1/worker.log, controller.log, active_worker.json and planned_jobs.json. Controller summarizes then independently verifies only once alljobs finish; no automatic Gitpush. Source numeric validation remains unresolved: direct official ACS subject API returned MissingKey HTML; no local Censuskey was found. Do not call the exact Dallas replication complete even if model checks pass. Broader annual ACS-feature reconstruction remains outside this run. Next: confirm worker progress, review final metrics/checks, replace report section3.5 placeholders, then commit/push the reviewed result update. Review date: December7,2026.




Last updated: December 7, 2026



## Presentation brief: December 7, 2026

Created output/pdf/ANALYSIS_PRESENTATION_BRIEF.pdf and editable ANALYSIS_PRESENTATION_BRIEF.md at the user's request. One-page summary includes MARTIAN, prior model experiments, key numeric results, denominator caveats and proposed refinements. No further training was authorized or run. Refinements are proposals; seeds/ablations/spatial tests and prospective validation remain outstanding.

## Current handover: December 7, 2026

Active repository: `C:\Users\lisas\Projects\Final project - eviction`, outside OneDrive. Set working directories explicitly; the chat may still open in the older OneDrive folder.

The current session is complete. The user selected denominator/alert checks first and deferred neural training. Read [DENOMINATOR_ALERT_REVIEW_RESULTS.md](DENOMINATOR_ALERT_REVIEW_RESULTS.md). The December 1 step 4 comparison remains frozen and verified: 270 jobs and 137,610 predictions. No new model weights or case forecasts were fitted today.

Acquired official 2022 and 2023 B25003 renter estimates and margins of error for all 198 tracts, giving 792 rows across the 2021-2024 snapshots. The 2023 release was December 12, 2024 and applies to May 2025-January 2026 issues; the 2024 release was January 29, 2026 and first applies at the February 2026 issue date. This acquisition updates rate exposure only, not all eight neural ACS features. Historical post-release corrections were not reconstructed.

Example tract 09009180602: renter estimates are 8 (MOE 16) in 2021, 76 (58) in 2022, 78 (59) in 2023, and 122 (76) in 2024. For May 2025, the forecast of 0.659 cases becomes 82.4 per 1,000 using 8 renters, versus 8.45 using the already-published estimate of 78. The newer estimate still has a relative MOE of about 76%. Overlapping five-year windows do not establish actual annual population growth.

In the primary following-month MARTIAN check, updated raw-rate top-three lists still select only tracts with fewer than 100 estimated renters. They capture about 0.46% of observed positive case excess and 3.59% of proportional excess. Count-priority lists capture 6.33% of case excess but 2.21% of proportional excess. These are different planning goals on reused outcomes, not a validated policy winner. Requiring one expected excess case and two per 1,000 selects two areas per month on average, with no selections in 3/9 months. Precision for the one-case observed event is 33.3%, versus 11.1% for forced lists, and mean event recall is about 2.16%. With only three slots and 26-39 qualifying areas per month, even perfect hindsight selection would average about 10.35% recall. This capacity bound is diagnostic, not a forecast rule. Expected-count cutoffs are not event probabilities or validated definitions of need. Floors of 100/250 were diagnostic scores, not adopted exclusions or literal filing rates.

Evidence is under `output/denominator_alert_review_v1/`: policy_summary.csv, origin_policy_metrics.csv, selected_top3_context.csv, cohort_coverage.csv, selected_exposure_uncertainty.csv, capture_tradeoff.png/SVG, capacity_context.csv, checks.json and independent_checks.json. Checks reconciled 17,280 policy/origin rows, 22,104 selected-context rows, 576 exact legacy replays and an unchanged source-forecast hash. The declared review is denominator_alert_review_v1_spec.json. Reproduce with acquire_denominator_history.py, review_denominators_alerts.py, enrich_denominator_review.py and verify_denominator_review.py in native ARM64 .venv; TensorFlow is unnecessary for these checks.

Next: write the follow-up protocol distinguishing a ranking/watchlist from a qualifying alert, retain both case-volume and proportional-pressure diagnostics, and specify exposure/threshold sensitivities before further model comparisons. Then resume step 5's remaining seeds 1711/1712, paired branch ablations and geographic transfer. No production ranking rule was selected from these reused outcomes. Direct subject-table numeric validation and broader annual ACS-feature updates remain separate tasks. Step 6 is the final replication report/dashboard review; 211 remains deferred. The housing-support resource webpage is the second core workstream in HOUSING_RESOURCE_WEBPAGE_PLAN.md.

## November 10 direct three-month-total experiment (historical)



User authorized proceeding with the recommended analysis. Read `THREE_MONTH_MODEL_RESULTS.md`, `three_month_experiment_spec.json`, and `output/three_month_experiment/summary.json`. Implemented `run_three_month_experiment.py`, `verify_three_month_experiment.py`, and `summarize_three_month_influence.py`. No bias correction, source refresh, live forecast, deployment or partner outreach. Monthly outputs unchanged.



New target is actual sum during t/t+1/t+2 at forecast origin first day of t, in cases and rate per fixed2021renters. Directly trained on total; NOT sum of forecasts made at later origins, and NOT substitution of a historical average for actuals. Baselines 3xlatest/mean3/mean6 and actual same3months lastyear. Same feature groups, OLS and standardized ridge [0.1,1,10,100], validation selection, rolling expanding fits with complete labels available. Primary total label availability t+4, slower t+5; Jan-Mar23 labelMay1. Val originsJul-Dec24 endsFeb25; primary val labelsApr1 and slowerMay1. EvaluationMay25-Jul26 (last outcomeSep26), excludesJan/Apr26origin missinginputs,13origins x32tracts=416commonkeys. IncompleteAug/Sep26origins notscored. RawJan/Apr26counts can enter other complete outcomes.



Validation selected mean6 baseline and OLS history+structural model (validation MAE3.8444/3.6048). Evaluation total-rateMAE baseline4.2702 vsOLS4.1780 (~2.2%reggain); RMSE6.3402/5.7581. CountMAE baseline3.9159 vsOLS4.0103, renterweightedrateMAE3.4628/3.5463 => baseline better for volume-weighted objective. Signedratebias+.3298/+.7034. OLS wins7/13origins and15/32tracts. FinalJul-Sep26window drives most meanadvantage; excludingit advantage shrinks-.092 to-.011. Do not cherry-pick finalperiod or claim broad superiority.



Overlapping rolling outcomes imply dependence/double counting. Non-overlap anchoredMay25/Aug25/Nov25/Feb26/May26:160rows/5windows, baseline4.5548 vsOLS4.5961 => narrowbaselinewin. Uncertaindenomexcludedrefit29tracts/377rows: baseline3.9863 vsOLS3.9094rateMAE butOLSstillworsecountMAE. Slowerdelaysmatched352rows/11origins: baseline4.2941 vsOLS4.1031rateMAE; countMAE4.0241/4.0255essentiallyequal. Settingslocked fromprimaryvalidation. NormalizedMAE/3notdirectlycomparablewithmonthlytask, as outcome/horizon changed.



Independent verification passed true3monthsum, completeoutcomes, training+selectionlabeldates, identical416keysacross12methods, validationonlychoices, nonoverlapspacing and rate/caseconversion. Chart visuallyinspected. No significance test on correlated rows. Next: review project objective (case volume vs rate intensity vs sudden spikes), keep baseline+simple structuralreg as research comparators, prioritize directearlydistress/prospectivesnapshots or practitionerreview. Do not apply calibration or launch unbounded feature/model search on inspected history.



## November 10 missed-increase persistence follow-up (latest)



User authorized looking further into missed increases after clarifying same-month prediction/actual comparison vs historical baselines. Continued requested no-correction policy. Read `MISSED_INCREASE_FOLLOWUP.md` and `output/missed_increase_followup/followup_summary.json`. No refit, calibration or source refresh. Declared `missed_increase_followup_spec.json`, then ran `analyze_missed_increase_persistence.py` and independent verification.



Uses the same73larger event-months,72regression full-magnitude misses. Frozen original available3monthreference for subsequent months. Of72misses:52neitherfollowingmonthclearsmaterialthreshold,11firstonly,5secondonly,1both,3censored.69complete,75.4%neither. This means no further material excursion under this threshold, not return to baseline or absence of distress. Examples:1427Feb26cases15->3->5;1408Sep25 14->15->7;1408Oct25 15->7->17;1413.01May26 8->10->12 withregressionnear4. Plots inspected.



Addressed event overlap: identify observed consecutive threshold episodes from full2023panel (including Jan/Apr26missingforecastmonths).73evaluatedeventsrepresent60episodes.57regressionmissesareactualepisodeonsetswithforecast;54completeonsets:42neither,9firstonly,2secondonly,1both,3censored. This supports broad pattern without counting every month of a rise as independent. Episode grouping uses moving original reference bymonth, persistence uses frozenreference; document distinction.



For17missed-eventwindows with observed continuing material pressure and an available laterforecast,2laterforecasts cross fulloriginalthreshold and14riseanyamountaboveoriginalreference. Do not claim model causally reacted: t+1forecast cannotyet see eventmonth under2monthdelay; t+2may.17/72missesalreadyhadpreviouscalendar-monthactuals elevated relativeoriginalreference (unavailable atforecast). Reportinglagconstrains somewarnings butisn'ta completeexplanation. Missingfollowups/forecastsnotfilled;3censorednotcountedasresolved. Rawpredictionhashunchanged.



Recommended next experiment: explicitly redefine target as next3months total filing pressure, with release-aware label date and chronological validation; keep spike-event probability separate. This has NOT been implemented and doesn't silently replace monthly actuals by an average. User may choose direction; avoid promising aggregation improves performance. Direct distress/partner signals still notsecured. No operational triage or deployment.



## November 10 tract errors and missed increases (latest; no correction)



User explicitly said not to apply a correction, then authorized tract-level error and missed-increase analysis. Follow that preference: all current forecasts remain uncorrected. Calibration outputs are exploratory archived research, not adopted forecasts. Read `TRACT_ERROR_ANALYSIS.md` and `output/tract_diagnostics/diagnostic_summary.json`. No model refit or data refresh in this step.



Added `tract_diagnostic_spec.json`, `scripts/analyze_tract_errors.py`, `scripts/verify_tract_diagnostics.py`. Used v2 same544keys/32tracts/17months; compared selectedOLSstructure against mean6 and descriptively other fixed models. Operational increase reference is mean of latestavailablemonths t-2,t-3,t-4, NOT unavailable t-1. Illustrative larger event = >=2rateunits AND >=2cases above that mean; full predicted magnitude uses same thresholds. Full nine threshold combinations saved; not optimized or partner-approved. Added distinction between any upward warning of a larger event and forecasting full magnitude, plus threshold-free descriptive ranking. These are diagnostics of existing regression outputs, not fitted classifiers.



Regression wins MAE within9/32tracts (same rate/count win count necessarily, because each tract has fixed denominator). Worst5rate-error tracts1402.00/1403.00/1411.00/1426.04/3614.02 explain33.2%rateerror; several have small denominators. Three flagged high-MOE tracts explain16.7%rateerror. Worst5count-error tracts1408.00/1415.00/1425.00/1427.00/1426.05 explain24.6%count error. Do not treat these as automatic support priorities.



Any-size rises:210events; OLS146caught/307warnings (recall69.5%, precision47.6%,161falsewarnings), mean6 134caught/258warnings (63.8%,51.9%,124falsewarnings). Larger events:73/544. OLS predicts full magnitude1/73 vsbaseline3/73; HOWEVER any upward forecast weakly warns for45/73 for BOTH methods. That weak rule yields262falsewarnings OLS vs213baseline for the larger-event outcome. Don't misleadingly say it detected only1increase overall. Predicted-change ranking AP.180OLS/.209baseline vs.134prevalence, AUC.564/.618. No strong early-warning claim.



Largest missed count increase: tract1427.00 Feb2026, observed15 vs prioravailablemean4.33, predictedchange+1.39 vsobserved+10.67. Other examples1403Dec25,1416Oct25,1408Oct25,1425Jul25. Charts show smooth forecasts missing spikes and small-denominator volatility. Examples selected transparently by errors, not representative samples. Figures visually inspected; source prediction hash unchanged and independent checks on event arithmetic/keys/confusion matrices passed.



Next recommended analysis: distinguish isolated spikes from sustained rises, test descriptive persistence before changing targets/models. Multi-month pressure planning vs imminent spike probabilities are distinct tasks; any new classifier or aggregation needs a declared fresh evaluation. Do not apply calibration, tune thresholds to inspected outcomes, or remove inconvenient tracts without explicit analytic justification.



## November 10 bias calibration and selection-timing correction (latest)



User asked why regression seems consistently wrong in the same direction and whether it can be corrected. Read `BIAS_CORRECTION_RESULTS.md` and `output/bias_correction/bias_summary.json`. Original v1 overpredicted area-average rates in12/19months, underpredicted7; validation mean residual-.0272 but median+.3988. Direction is not constant; squared-loss conditional mean vs MAE/median, lagged response, pooling, coverage and skew are plausible contributors, not established causal findings.



Found an actual timing defect: v1 selected models with July-Dec2024 validation, but evaluated startingJan2025 before December labels' assumedFeb1release. Per-fit label checks had not caught selection-label availability. Preserved original outputs; flagged v1 report/atlas as archived. Added `model_experiment_spec_v2.json`; default `run_panel_experiment.py` now uses it and writes `output/panel_experiment_v2/`. Evaluation startsMarch2025 to satisfy both primary and slower validation-label release. Current evaluation:544rows/32tracts/17months, still exploratory. Same chosen baseline/OLS; scores mean6=2.09865, selected OLSstructure=2.14688. Retained months' forecasts unchanged; aggregate scores differ due period exclusion. All selection and fit availability checks pass.



Predeclared four exploratory correction rules before follow-up scoring (`scripts/test_bias_correction.py`), saved every result. On same544rows: fixed validation mean correction MAE2.15405, fixed validation median correction2.06868, rolling6mean2.11304, rolling6median2.06136. OriginalOLS2.14688, baseline2.09865. Fixed median subtracts.39884rate units, improves OLSMAE3.6% and baseline1.4%, but mean signed error changes+.18660 to-.21214. Rolling mean reduces mean bias to-.01902 but not baselineMAE; rollingmedian reducesMAE most but mean signed error-.47598/RMSE3.17095 (worse tail/aggregate bias). Do not cherry-pick or deploy a correction based on this already-inspected period. Need prospective confirmation and choice of service-relevant objective.



Calibrations use prior out-of-sample errors only: rolling last6availablemonths filtered by assumedlabelrelease<=origin; fixed offsets use validation fully available beforeMarch. Future-error perturbation check passed. Saved calibration audits, monthly/tract errors, predictions, metrics and chart. Chart visually inspected. Updated experiment verification covers selection availability, common keys, recomputed errors, clipping and uncertainty exclusion.



Map builder defaults updated to `panel_experiment_v2` and new `output/map_atlas_v2/` (17 rate maps+latest count map), preserving old atlas. Verified544sourcejoins and18mapimages. V2 maps show uncorrected regression, not exploratory corrected estimates. README and results index direct to current analysis; old v1 tables remain marked historical. Next: explain objective trade-offs to user, review calibration as hypothesis, and avoid further opportunistic searches over this period. No live deployment, new operational forecast, partner outreach or service triage.



## November 10 retrospective maps (latest status)



User asked to proceed with the next step after the explanation of ML/train/validation/evaluation. Built the previously proposed local retrospective comparison atlas. Read `output/map_atlas/ATLAS.md`. There are 19 monthly rate-comparison PNGs (2025-01 through 2026-09, excluding 2026-01/04), plus September 2026 count comparison and editable SVG versions of the latest maps. Each compares observed geocoded filings, validation-selected mean6 baseline and OLS history+structure on exactly the same 32 tracts. No new model fitting, future forecast, browser/signed-in access, hosted website, publishing, or operational triage.



`scripts/build_map_atlas.py` projects native NAD83 geometry (EPSG4269) to NAD83 UTM18N (EPSG26918) with pyproj, added/pinned in requirements. Fixed color bins [0,1,2,4,6,8,12,20,30] across all rate maps; scale bar/north arrow; 3 uncertain-denominator tracts hatched; forecast origins explicitly labeled simulated. A count view avoids confusing high rates with high case volume. September 2026 has116 observed mapped cases vs126.2 baseline expected cases and134.4 regression expected cases; area-average rates2.84/3.59/4.04 respectively. These are geocoded mapped cases, not citywide totals or household probabilities.



`mapped_tract_month_values.csv` (608 unique keys) contains source rates, case counts, forecasts, errors, denominator and flags; `monthly_map_summary.csv` summarizes months. `atlas_manifest.json` records selected models, CRS, bins, input hashes and excluded months. `scripts/verify_map_atlas.py` passed exact outcome/prediction joins, rate-count arithmetic, flags, image existence and scale checks. Latest rate/count figures were visually inspected. An existing shapely.ops.transform deprecation warning does not prevent rendering; update in a future dependency cleanup if needed.



Next: review maps with the user, especially rates versus counts, geographical misses, the fixed denominator and coverage caveats. A genuinely interactive map or hosted dashboard would be a separate product step; the current deliverable is a static local research atlas. Preserve the honest result that regression did not consistently outperform mean6. Direct early-distress feeds and prospective releases remain the substantive next data improvements.



## November 10 model experiment and live-frequency assessment (latest)



User requested an estimate of achievable live frequency and authorized staged model building. Completed both. Read `LIVE_UPDATE_ASSESSMENT.md`, `PANEL_MODEL_RESULTS.md`, and `output/panel_experiment/experiment_summary.json`. No operational future forecast, map, scheduling, deployment or outreach created. Earlier "no panel model fit" status below is superseded.



Saved `model_experiment_spec.json` before first panel fit: OLS and StandardScaler+Ridge, four feature groups, ridge alpha candidates [0.1,1,10,100], four historical baselines including mean6, clipping to zero fixed before fit with raw scores retained. Monthly expanding fits from Jan2023; labels must have assumed availability <= fit origin. Validation July-Dec2024. Hyperparameters/candidate choice based only on validation. Evaluation Jan2025-Sep2026 minus Jan/Apr2026, 608 common forecasts across 32 tracts / 19 months. Earlier released eval labels can enter later fits (valid rolling evaluation); no hyperparameter re-selection on eval.



Validation chose trailing_mean_6 baseline and ols_history_structural learned model. Eval MAE rates: mean6 = 2.1081, selected OLSstructure=2.1368, ridge structure+dynamics alpha100=2.1337, allgroups ridge100=2.1390; mean3=2.2463, seasonal=2.5253, latest=2.6595. Selected OLS is ~1.4% worse on primary MAE, but lower RMSE (3.088 vs3.134). Count MAE1.929 baseline vs2.012 OLS per tract-month. No consistent evidence additional indicators beat the stronger baseline. Bootstrap selected difference +.0287 with descriptive95% interval[-.0636,.1162]; exploratory not confirmatory.



Sensitivities locked primary settings. Exclude 3 uncertain tracts:551 rows, baselineMAE1.9567 vsrefitOLS1.9624. Extra 1 month source lag / +7 days claims (`build_model_panel.py --extra-lag-months 1` -> output/model_panel_slower) compared on544 shared keys: slowerbaseline2.1578 vs slowerOLS2.1320; originalbaseline2.1199 vsoriginalOLS2.1369 on same keys. Ordering is sensitive; do not state all ML is uniformly worse. Twelve retained methods, predictions, coefficients, errors by month/tract, sensitivity predictions, and828 audit rows saved. Verification script passed; chart rendered separately and visually checked. `run_panel_experiment.py` is reproducible; `render_panel_results.py` avoids refit for chart-only changes.



Live recommendation: monthly tract-level forecast, optional weekly regional economic watch. EV monthly publication advertised, but our November 10 file still updated October 10 with partial October. BLS metro schedule has October 2026 release December 2; don't assume that's exact CT city API timing. Zillow monthly data, exact ZORI day unverified (16th note on its page applies sales metrics, not necessarily ZORI). Claims weekly Thursday 8:30 ET, holiday exceptions, initial/continued different lags. ACS annual release but frozen 2017-2021 background needs newer vintage/crosswalk before an operational current-data claim. Current additive model's city/state feature contribution is identical across tracts; weekly regional updates cannot create independent neighborhood warnings. Selected OLS does not use claims; the monthly experiment does not validate weekly forecasts.



Next useful direction: review honest model finding with user; develop a retrospective comparison map if wanted, or pursue actual early-distress feeds and prospective source snapshots. Do not run unbounded feature searches on the inspected 2025-2026 period. Live gates: actual release calendars/current ACS, filing coverage reconciliation, historical revisions/prospective validation, and service-partner actionability remain open.



## November 10 panel alignment (latest status)



User agreed to aligning publication timing and geographic units before testing predictors. Built `panel_spec.json`, `scripts/build_model_panel.py`, `scripts/check_filing_geography.py`, and independent `scripts/verify_model_panel.py`. Read `MODEL_PANEL_NOTES.md` and `output/model_panel/panel_summary.json`. No new model fit or risk map; old city results untouched.



Candidate panel: 32 tracts x 45 target months Jan 2023-Sep 2026 = 1,440 rows. Fixed 2017-2021 ACS, released Dec 8, 2022, joins to same 2020 tract IDs as ETS target. Target is geocoded cases per 1,000 estimated 2021 renters, not individual/current-household risk. Forecast origin is first day of target month. Assumed monthly observation lags: filings 2 months, city unemployment 3 months, city rent 2 months; claims require week-end+14 days and four valid consecutive weeks. Exact release calendars/as-of revisions remain unverified. Stored monthly timing provenance and input hashes; don't call it leakage-free or real-time validated.



Feature groups: history (5), +3 declared static measures (severe burden, household poverty, renters in 5+ buildings), +3 dynamics (city unemployment, 3-month unemployment change, 12-month city rent growth), +2 state-claims averages. All groups with dynamics have 1,376 eligible rows: missing Oct 2025 unemployment affects Jan 2026 level and Apr 2026 three-month change; no filling. Use common rows for comparisons. Dates/GEOID/labels/quality diagnostics excluded from numeric features; uncertainty flags for sensitivity. ZIP/metro rents and old town claims excluded from primary comparison for geography/coverage reasons.



Investigated filing discrepancy with same original CTData public aggregate snapshot and official Census tract 2010-2020 relationship file (saved under data/alignment with provenance). CTData uses older IDs (31 city tracts); ETS/ACS uses selected 32 current IDs. Official crosswalk land containment used for aggregate city comparison only; no case reallocation. For 81 overlapping months: CTData town 9,589, ETS selected 2020 tracts 9,098, CTData older tracts 8,301. Identifier union doesn't fix counts. Difference remains unresolved (could include missing geography, revisions and processing). Reject earlier simplified-geometry containment diagnostics in data/alignment; use output/model_panel/filing_product_reconciliation.csv instead. Same-month deficit metrics are kept in a separate NOT_predictors file.



Checks passed: panel uniqueness and all 32 tracts each month, assumed availability never later than forecast origin, shared city/state context consistent, excluded labels/diagnostics, sample January 2023 filing-history lookup uses November 2022, and unemployment missingness propagates correctly. All local scripts ran successfully.



Next: lock a retrospective panel comparison and chronological fit dates, gate training labels by label_assumed_available_at <= fit date, preprocess using training data only, compare feature groups and stronger historical baselines on identical months. Add a longer-lag sensitivity and high-denominator-uncertainty sensitivity. Calendar 2025-2026 outcomes were already explored in the city pilot, so do not call them an untouched confirmatory test. Retain live-map limitations until publication/revision/coverage and partner-use questions are addressed.



## November 10 expanded data pull (latest status)



User authorized pulling as many candidate indicators as practical. Read `DATA_PULL_RESULTS.md` and `output/expanded_indicators/coverage_summary.json`. This supersedes earlier â€œnot downloadedâ€ statements for the inputs below. No model refit, partner contact, authenticated session, or operational forecast in this step.



Downloaded 12 additional official ACS 2017-2021 tables (B25064/B17017/B25032/B25014/B25004/B25034/B22010/B19057/B25044/B11005/B07013/B25074), all matching the selected 32 city tracts. Adds 241 estimates+MOEs, 263 estimates across all 16 held tables. Prepared 20 named measurements (18 contextual candidates, one renter exposure, one quality flag), no missing cells among selected tracts. Originals under `data/expanded_sources/` total roughly 911 MB successful new source content; small city extracts under `output/expanded_indicators/`. Exact formulas/universes in feature_definitions.json. Do not treat hundreds of category counts as independent features.



Downloaded Zillow city, metro and five ZIP rent histories with 3-/12-month growth candidates. City/metro nonmissing Jan 2015-Sep 2026; ZIP start dates vary (06511 2015-01, 06510 2020-11, 06515 2022-04, 06513 2022-08, 06519 2022-12), some gaps. ZIP-to-tract matching not done. All are observation-period values, not yet release-date shifted.



Added BLS city employment/unemployment-count/labor-force series, Jan 2017-Sep 2026, 117 monthly observations each and one missing observation each, complementing held unemployment rate. Town initial UI claims downloaded from CT portal (899 New Haven weeks, 2005-01-09 to 2022-06-19); continued claims (182 weeks, 2019-01-05 to 2022-06-18). These archives stop too early for a post-2022 first-available ACS experiment. Monthly observed-week summaries are not full-month guarantees. FRED statewide initial/continued claims downloaded as broader context: 2,144 weeks each, through Oct 31/Oct 24 2026 respectively, 14 missing observations each. Do not equate state, city and tract measures or sum continued claims into unique monthly people.



211 returned public HTTP 403; no help-seeking history obtained. Direct HUD CHAS/subsidy pages returned empty content; correctly marked failed, not datasets. DataHaven's discussion page did not expose a historical download in the inspected text. Pre-filing arrears/notices, utilities, provider capacity and owner/property histories remain unsecured.



New scripts `fetch_expanded_indicators.py` and `prepare_expanded_indicators.py` ran successfully. Download manifest includes URLs/dates/hashes and failures (24 successful files including metadata; three failed endpoints). Preparation checked tract matches, numeric sentinel handling, bounded shares, duplicate keys, date coverage, and missingness; no model fitting. Existing city pilot outputs untouched. Next: verify publication lags and source definitions, resolve filing reconciliation, then declare a small staged panel feature comparison. Continue pursuing 211/current town claims only through public sources or explicitly authorized provider requests.



## November 10 indicator literature/source investigation



User requested a wider search for housing-distress precursors and candidate variables. Read `INDICATOR_RESEARCH.md` for evidence, source links, more than 50 proposed measurements/transformations, access status, caveats, and staged model comparisons. This turn researched candidates; it did not acquire a new historical predictor feed or fit any model.



Main findings: aggregate pre-filing arrears/payment difficulty is a high-priority mechanism-specific signal but not yet accessible; employment/income shocks, 211 rent/utility assistance demand, severe rent burden, and landlord/property context merit investigation. Evidence from Dutch eviction orders, US pandemic surveys, and St. Louis property classification does not establish New Haven tract forecasting importance. United Way CT explicitly advertises near-current ZIP/region 211 needs data; historical exports, definitions and pre-/post-filing timing are not verified. CTDOL advertises town claims, but its claims page rejected this public web request. HUD CHAS, HUD subsidy data and Zillow are new product leads; no required local extracts downloaded yet. Housing-code and utility-arrears data remain leads, not secured history.



Additional ACS table titles/universes were verified from saved 2021 table shells (e.g., B25074, B25064, B17017, B25032, B25014); estimates not yet downloaded. Do not treat successive overlapping ACS five-year differences as monthly/annual shocks. Household Pulse changed into HTOPS and is not a continuous New Haven tract signal. Preserve fixed-vintage/release-aware evaluation. Next acquisition priority: 211 history and CTDOL claims, alongside a small justified ACS expansion; broad candidate inventory must not become unrestricted feature fishing.



## November 10 data-access audit



User reiterated the goal: an early-warning map using indicators available before future filings, to guide supportive outreach. Today's task was to establish data access before expanding the model. Read `DATA_ACCESS_AUDIT.md` and `output/data_access_audit/summary.json` for the current evidence; this section supersedes older unresolved-denominator/geography statements below.



Downloaded official Census ACS 2017-2021 bulk tables B25003/B25070/B19013/B23025, including MOEs and table shells; official 2020 Connecticut tract/place boundaries; Eviction Lab dictionary/methodology; and BLS monthly city unemployment data. Census API still returned Missing Key, but bulk files worked without credentials. National originals retained with hashes and provenance in `data/access_audit/` (roughly 240 MB total sources). Public unauthenticated retrieval only; no personal apps or messaging accessed.



Verified 32 nearly fully contained New Haven city tracts, all matching ACS and Eviction Lab GEOIDs. Extracted 2,592 tract-month rows (Jan 2020-Sep 2026), no duplicate keys, all 32 tracts present every month, 680 explicit zero cells. All 32 tracts have positive renter estimates and usable rent-burden/income/employment estimates; three renter denominators have MOE >30% of estimate. ACS estimates were released Dec 8, 2022: do not use them as known predictors earlier. Later ACS releases change Connecticut county-equivalent codes; do not join them blindly. Saved geographic derivative is native NAD83 EPSG:4269; reproject for a strict WGS84 web map.



Tract/town reconciliation is not resolved: 9,098 selected-tract filings vs 9,589 town filings over 81 months, deficit 491 (5.1%), six months matching exactly. Missing geocodes are plausible but not established as the cause. Both datasets share underlying provider lineage. The refreshed Eviction Lab URL still reports Oct 10, 2026, and contains partial October; CTData map config reports Nov 4, 2026, but saved city snapshot remains unchanged.



BLS series LAUCT095200000000003 verified via official la.area/la.series mirror as New Haven city/town unadjusted unemployment rate. API returns 2017-Sep 2026, missing Oct 2025. API catalog disabled; metadata mirror has older end period but confirms identity. Monthly release timing and historical as-of values unverified. This is citywide context, not a tract-specific monthly distress signal.



Scripts: `scripts/audit_data_access.py` fetches/caches sources with provenance; `scripts/build_access_audit.py` produces joined indicators, selected geometry, tract counts, reconciliation, and summary. Local audit ran successfully. pyshp added to project environment and requirements pinned. No model refit and no predicted risk map built today.



Decision: essential public inputs for a retrospective tract pilot are accessible; complete data for a live triage tool are not secured. Direct tract-month arrears, pre-filing notices, current help-seeking, and service-capacity data remain gaps. Next: review audit with user, resolve discrepancy/latency, select feature vintages and declare panel evaluation before fitting; seek a partner aggregate feed only if user authorizes outreach. Do not overstate background ACS as a timely pre-filing signal.



## November 9 review



Read `AGENT.md` and the referenced planning documents, implementation, saved results, audit, and rolling-validation table. Printed the requested ASCII bunny. No data refresh, model refit, or external outreach was performed during this review.



Recommendation: prioritize source completeness/zero conventions/reporting latency, then city/tract boundary compatibility and renter-household denominators before expanding the model. Existing city-count results favor the trailing-three-month baseline (test MAE 18.87 versus regression 20.77). The six regression inputs are counts at lags 2/3/4/12 plus sine/cosine calendar seasonality. Annual rolling checks currently compare regression only against persistence; include the stronger trailing-average and seasonal baselines in any next declared validation comparison. Preserve the inspected test period as a reported result, not a tuning resource.



Updated `PILOT_PLAN.md` to remove obsolete implementation status and align its model/target table with the current proposal. The proposal's data-status table still describes initial discovery rather than current implementation; see its implementation update below. Next concrete deliverable should be a source/geography/denominator feasibility audit, followed by descriptive tract counts and rates only if those checks pass.



## User goal and confirmed choices



Build or flesh out a manageable machine-learning pilot for CPSC 1710, focused on New Haven eviction support. The user selected regression: forecast how much filing pressure is expected next month. HW6 is final-project planning, not a separate modeling technique. The user wants a fuller proposal incorporating notes from another AI conversation, and a handover for future sessions.



## Read first



- `PROJECT_PROPOSAL.md`: newest, fuller proposal; takes precedence for the current model/target direction.

- `PILOT_PLAN.md`: initial critique, candidate sources, and provisional four-week plan; schedule is an assumption, not a deadline commitment.

- `AGENT.md`: project guidance; this singular filename was requested and may not be automatically loaded by coding tools.

- `project_brainstorming.md`: original idea; preserved unchanged.



## Current proposed design



- Question: can regression improve next-month aggregate filing-rate forecasts over simple historical baselines?

- Preferred target: filings per 1,000 renter households; retain counts for interpretation.

- Preferred unit: census tract-month within New Haven city, subject to a source/boundary audit. Other AI notes suggested ZIP codes; geography is not finalized.

- Initial learned model: small linear regression on rates, alongside last-observation, trailing-mean, and seasonal-naive baselines. Ridge or Poisson models are optional later extensions. This updates the initial plan's preference for starting with Poisson count regression.

- Start with filing history; add compatible housing indicators as a separate experiment to measure incremental value.

- Evaluate with chronological splits, rolling validation, MAE, secondary RMSE, geographic error, and population-size sensitivity. No random row split.

- Keep legal-support mismatch as an optional descriptive extension. Do not turn this into an individual homelessness or intervention-effectiveness model.



## Course context



Read `C:\Users\lisas\OneDrive - Yale University\Documents\Semester 5\Intro to AI Apps\Syllabus.pdf` using PyMuPDF text extraction. Syllabus explicitly covers linear classifiers, neural networks, language models, foundation-model APIs, and agents. It does not identify HW6 or explicitly list regression. User clarified HW6 is project planning. Final project comprises proposal (5%), presentation (5%), code + writeup (5%). Emphasis: clarity, honest findings, reproducible code, and AI credit. Human-only reflections must stay human-written. Actual proposal deadline and detailed rubric not yet provided.



## Supplied notes



Read the attachment at `C:\Users\lisas\.codex\attachments\b7a9b0e2-2642-4b93-8aea-dc92f3e28ecd\Pasted text.txt`. It contains filing-rate forecasting ideas, optional random forests/boosting, legal-service gap ideas, and a broader homelessness-pipeline discussion. It also contains copied Mermaid CSS, encoding artifacts, hypothetical predictions, and incomplete source references. Do not treat its statistics or conclusions as verified evidence. The proposal synthesizes its ideas without adopting unverified numbers.



## Actual implementation status



An executable retrospective **city-count pilot** now exists. Read `README.md`, `scripts/run_pilot.py`, and `output/PILOT_RESULTS.md`. A regression was trained and historical holdout predictions generated. No tract-rate model, operational future forecast, map, application, or partner outreach exists yet.



Downloaded 72,488 Eviction Lab Connecticut tract-month rows (January 2020â€“partial October 2026) and a CTData New Haven town extract with 2,230 daily aggregate rows (January 2017â€“October 5, 2026). Raw aggregate inputs and source JSON records are in `data/raw/`. October 2026 is excluded. No duplicate city dates or state geo-months were found. Every month in the city history has some source rows; within-month reporting completeness remains unverified. There are 5,038 unlocated/sealed filings across the state file's entire period, not assignable to New Haven.



Model: ordinary linear regression on city counts, lags 2/3/4/12 plus sine/cosine month seasonality. One-full-month reporting delay is assumed, not verified (target t uses no later than t-2). Training eligible months: 60, through December 2022. Validation: 24 months in 2023â€“2024. Test: 21 months, January 2025â€“September 2026. No clipping or tuning; no negative predictions. Test MAE: latest available month 21.52 cases, trailing-three-month mean 18.87, seasonal naive 25.90, linear regression 20.77. Regression does not beat the best baseline. Annual rolling validation also saved; performance is not uniformly better than persistence. Do not repeatedly tune against the now-inspected test period.



This is a deliberate count/city fallback while denominator and tract compatibility remain unresolved. The desired tract-rate target is unchanged. Analysis runs successfully; the output chart was visually inspected. Results use revised public snapshots, not historical as-of releases. Source reuse terms still need review before redistribution.



Earlier web discovery found Eviction Lab Connecticut aggregate downloads, CTData eviction resources, LSC's New Haven tracker, and Connecticut right-to-counsel evaluations. See source links in the planning documents. Exact schemas, terms, time coverage, denominators, and geographic compatibility remain unverified.



## Environment and obstacles



- Workspace is this project folder on Windows; shell is PowerShell.

- Project `.venv` now contains pandas, scikit-learn, matplotlib, and shapely; exact versions are pinned in `requirements.txt`. Use `uv --cache-dir .uv-cache` because the default cache was not writable. See README for commands.

- Direct web inspection of the Eviction Lab download page previously returned HTTP 403.

- Ordinary Python network requests were sandbox-blocked. Escalated public-data requests succeeded, except the main Eviction Lab site returned 403. Its `dev.evictionlab.org` public aggregate links worked. No approval review rejected an action.

- Census API returned an HTML Missing Key page, not Census JSON; saved with `.response.html` suffix for transparency. Do not treat it as a valid denominator or assume that requested geography nesting is supported.

- CTData tract/town GeoJSON boundaries downloaded, but vintages and compatibility remain unverified. Not used in the city experiment.

- One inline shell command failed because of quoting; no files were affected. Prefer scripts or PowerShell literal here-strings for Python code.



## Next actions in order



1. Review the first pilot results with the user and explain the six input features, chronological holdout, and stronger moving-average baseline.

2. Verify source terms, filing completeness, zero conventions, and actual reporting delay. Reconcile city totals with an independent source only after confirming matching geography and definitions.

3. Verify city geography and tract vintages; select compatible renter-household estimates. Resolve Census access or locate a documented public aggregate download. Do not equate ZIP, ZCTA, city, and county.

4. Choose feasible history and forecast timing. If only revised historical releases are available, label evaluation retrospective rather than real-time.

5. Adapt the working city script into a tract-rate panel only after geography and denominator checks pass. Add housing features as a separately evaluated experiment.

6. Declare new model comparisons before evaluation; use validation to choose changes, since the original final test has already been inspected. Consider additional untouched data or clearly labeled exploratory results.

7. Update proposal and pilot plan based on the audit. Preserve honest negative findings if ML fails to beat baselines.

8. Verify any contextual statistics before including them in a submission. Ask for the detailed HW6 prompt/deadline when useful, without blocking independent data work.



## Resume prompt



Read handover.md, PROJECT_PROPOSAL.md, AGENT.md, and PILOT_PLAN.md. Continue the New Haven eviction-filing regression pilot by obtaining and auditing public aggregate data. Preserve the chosen regression direction and distinguish completed work from proposed work. Update this handover with decisions and results at the end of the session.


## New Haven housing-support directory â€” November 10, 2026

Created `NEW_HAVEN_HOUSING_SUPPORT_DIRECTORY.md` at the user's request. It organizes public-source entries by organization type, support category, and six overlapping stages: housing stress, threatened loss, filed eviction, homelessness, rehousing, and retention. Includes legal aid, public agencies, shelter/navigation and supportive-housing providers, specialized populations, affordable housing, practical move-in help and coordination networks. Sources and eligibility/access limits appear per entry; a timeline and support-type index provide alternative views.

Research used public websites only; no organizations were contacted. This is a broad working directory, not a guaranteed complete census or live capacity database. Shelter status, grants, waitlists, clinical referrals and current intake need provider confirmation. Specific uncertainty: Continuum emergency-housing funding/intake, City-only confirmation for Upon This Rock, and outdated seasonal/address information in some regional resources. Related programs are grouped under parent organizations; City departments and referral networks have separate role entries. Do not infer service gaps from office locations or organization counts.

Potential next step: review directory scope with the user, then confirm relevant providers' service territories, intake routes, available capacity and intended use of area-level forecasts. Obtain explicit authorization before contacting anyone.


## Product priorities and support-evidence audit â€” November 10, 2026

User agreed to parallel sustained-pressure and emerging-increase views, and wants evidence about the types of support arising locally only when meaningful data supports it. Created `SUPPORT_NEEDS_INDICATOR_REVIEW.md`: audited held indicators vs unsecured leads, distinguished model attribution from observed need, set interpretation/display gates, and outlined a saved-forecast ranking comparison. No model refit or bias correction, no operational tool deployed and no outreach.

Key finding: held tract data supports filing pressure and dated structural context; city/state dynamics cannot diagnose new tract needs. No secured tract-level arrears, utility distress, 211 demand or capacity feed exists. Tool should explicitly say specific emerging needs are undetermined until suitable evidence is acquired. Priority acquisitions: aggregate 211 category history, pre-filing payment distress via an authorized partner, and official aggregate LCI histories. Public 211 and LCI documentation rechecked; no usable new numeric feed obtained. LCI advertises daily refresh but has geography, provenance and 2024 measurement-break questions.

Next: declare a comparison of burden, intensity and emerging-increase rankings using existing uncorrected forecasts; evaluate useful alerts, missed onsets, burden capture and small-tract coverage. Keep monthly and three-month tasks distinct and label all current comparisons exploratory because outcomes were previously inspected. Counts remain useful secondary evaluation, but MAE alone is not the product success criterion. No automatic allocation or inferred service-gap score.



## Additional indicator acquisition and revised display scope ? November 10, 2026

User requested conversion of public data leads into acquired outputs and explicitly stepped back from recommending support interventions. Display important observed indicators, dates/geography/limits and validated model contributions, leaving professionals to interpret support needs. Updated proposal, pilot plan and the earlier support-needs review to reflect this.

See INDICATOR_ACQUISITION_RESULTS.md for the complete acquisition report. New raw sources/provenance are in data/lead_acquisition/ (request manifests in requests/); prepared extracts and checks in output/acquired_leads/. Acquired: LCI public aggregate city activity (181 metric-month rows, seven series Sep 2024?partial Nov 2026) and 33 district/status snapshots; DSS 2,471 town/TOA/month rows Jan 2023?Oct 2026 with 276 prepared cash/food-category-months; four ACS 2021 tables (47 estimates plus MOEs, five named context measures, 32 tracts); HUD CHAS 2016?2020 public ArcGIS records matching 32 pilot IDs and dictionary; HUD Dec 2020 subsidy snapshot matching 27 pilot IDs; 104 public WARN document-index entries, not extracted worker counts.

Scripts: scripts/acquire_indicator_leads.py and scripts/prepare_acquired_leads.py. The latter runs locally and passes row-count, identity, range, missingness and provenance checks. Original successful downloads are retained. No model refit, calibration, new validated feature importance or operational map implemented.

DSS zero-coded counts can represent suppression below five: original values retained, usable_count masked, no sum across overlapping TOAs. November LCI is partial; city histories and district snapshots are not tract histories. Official City linkage for lci.city remains independently unconfirmed due City-site 403. HUD is explicitly an older fallback: current bulk files returned empty responses. CHAS dictionary has possible label inconsistencies; ID overlap is not boundary validation. Missing subsidy records are not zero assistance. 211 still 403; DataHaven analysis provided no numeric export; direct arrears/utility distress/current town claims/capacity feeds remain unresolved. No provider outreach or access-control bypass.

Next: resolve availability/provenance gates, then separately evaluate city benefit and housing-code feature groups on chronological validation. Keep existing forecasts unchanged and do not call newly acquired variables important until validated. Preserve the separate sustained-pressure/emerging-increase evaluation plan.


## 211 access follow-up and assistance interpretation ? November 10, 2026

User asked to pursue 211 access and raised the chicken-and-egg relationship between distress and assistance. Created 211_ACCESS_AND_INTERPRETATION.md and 211_AGGREGATE_DATA_REQUEST_DRAFT.md (unsent). Rechecked Counts (403); inspected CTData ACE/211 subset (children/families; 2018?June 2023 per page), its public CSV route (404), and its advertised download (successfully acquired but verified as YRBS ACE/PCE survey workbook, not 211). Data Pulse FAQ lists no Connecticut coverage and says downloads unavailable. State catalog search returned unrelated Birth to Three data. Data Glance is service-listing updates, not demand history. No usable 211 numeric series acquired. Supplemental manifest: output/acquired_leads/211_followup_manifest.json.

Concrete next access route: user-reviewed aggregate request to United Way CT via official contact form/admin office, asking for research/data-team routing. Draft requests monthly rent/utility/eviction request counts, actual available geography, counting/suppression/timing/channel definitions, referrals and gaps separately, and receipt/outcomes only if recorded. CT HMIS has an explicit aggregate request form for housing/CAN data, a separate pathway rather than a replacement for all 211 needs. No messages or forms sent.

Interpretation: requests are help-seeking, referrals are not actual assistance receipt, and neither establishes resolution. Underlying distress can increase both requests/receipt and later filings; targeted assistance may reduce risk relative to the recipient's own counterfactual while recipients remain higher-risk than others. Coefficient sign establishes neither harm nor benefit. Our forecast estimates future recorded filings in the observed service/policy environment, not untreated need or prevented filings. Show observed help-seeking separately even when forecasts are flat; do not call low request counts low need. Temporal lags prevent some look-ahead but do not resolve selection, reverse causality or aggregate ecological ambiguity. Keep aid/requests/receipt separate in candidate feature groups; no model refit or intervention recommendations.


## Continued 211 pursuit: first numeric snapshots ? November 10, 2026

User asked to keep pursuing 211 access. Created 211_ACCESS_PURSUIT_UPDATE.md and scripts/prepare_211_published_summaries.py. Downloaded three public UWGNH ALICE one-page reports (2025 service requests: regional service area and Senate districts 10/11), extracted text and visually inspected full-page renders using PDF skill. Saved 18 directly published total/share measurements in output/acquired_leads/211_published_2025_summaries.json. Sources/hashes retained; preparation script validates transcribed numbers against text and provenance. This is new numeric 211 context but NOT monthly/tract history. Exact date windows, geography allocation/deduplication unclear; overlapping district totals must not be summed or reconciled as disjoint counts. No category counts inferred from rounded percentages.

New strong lead: CTData Children & Families page advertises May 2026 OEC Local Needs Assessment workbook including 211 calls. Public link redirects to Microsoft sign-in; stopped without authentication. Ask CTData for public aggregate workbook or 211 tab at info@ctdata.org (State-published special-data-request route). Another concrete route: UWGNH 203-772-2010, asking who prepared their 2025 211 report tables and for underlying monthly extract; state operator UWCT remains primary source. DataHaven contact route also verified, with independent-project assistance limitations. Short first-contact draft in new report; full earlier draft preserved. No messages or form submissions sent.

Followed official housing-profile map/profile assets and downloaded New Haven 2020/2022 PDFs, but text yielded no 211 metrics. Public linked repository 404. Do not claim these are 211 datasets. Old blockers remain; no new usable time series. Next meaningful access step is a user-authorized provider inquiry, with a small existing 2023-latest monthly rent/utility/housing-request extract as first ask. Current raw request manifests are 211_followup_round4 through round9 in data/lead_acquisition/requests.


## Direct 211 access diagnosed - November 10, 2026

User reports dashboard is visible to them and asked to extract directly. Inspected actual HTTP error bodies/headers rather than relying on status alone: both HTTP/HTTPS return Cloudflare `Cf-Mitigated: challenge` and Just a moment HTML. No dashboard source or data endpoints obtained. Saved diagnostic headers/body locally; no credentials/session access or challenge circumvention. Created 211_DIRECT_ACCESS_DIAGNOSIS.md. Official flyer confirms PDF report icons. Best next route is a public report export from the user-accessible page (or public HTML-only save to inspect advertised assets/routes), before assuming provider outreach is necessary. Do not ask for HAR/cookies/browser profiles. No numeric time series acquired.


## User-supplied 211 API portal reviewed - November 10, 2026

User supplied https://apiportal.211.org/. Inspected official homepage, FAQ, API listing, Explore and AnalyzeData docs. Created 211_API_PORTAL_ASSESSMENT.md. Public API descriptions primarily concern resource organizations/services/locations; no public CT needs-history operation verified. Official NDP docs do allow some contributors' contact/needs data and authorized third-party access, so do not categorically dismiss the portal. Need confirmation of United Way CT contribution, product/endpoint, history/geography and permission. Trial access is limited and not proof of CT call data. Public APIs listing yielded no operation schema via text tool. No account, subscription, credentials, API calls to protected operations or external messages. Assessment includes precise unsent access question.


## Sustained-pressure and emerging-increase rankings completed - November 10, 2026

211 explicitly parked by user; no further 211 work. User authorized planning-ranking comparison. Declared planning_rankings_spec.json before new calculation (outcomes already inspected, exploratory). Implemented scripts/compare_planning_rankings.py and independent verify_planning_rankings.py; outputs in output/planning_rankings/ and report PLANNING_RANKINGS_RESULTS.md. Saved forecasts unchanged; no refit, bias correction or new indicators.

Monthly: 544 rows, 32 tracts, 17 origins Mar2025?Sep2026 (Jan/Apr2026 absent), 2,043 cases, 73 illustrative material event-months and 58 known onsets. Primary threshold >=2 cases AND >=2 per1,000 above available three-month mean. Top3 regression count captures22.3% cases,8/73 events,6/58 onsets,8 unique tracts; zero slots to smallest renter quartile. Top3 regression rate increase captures5.6% cases,11/73 events,8/58 onsets,19 unique tracts;24/51 slots smallest quartile. Baseline rate increase catches10/73, so regression advantage is only one event. Full-threshold regression alerts just5,1 true,13 empty origins.

Top5 rate increase catches16/73 events, still weak. Count tract1415.00 appears all17 origins. Rate-change tract1421.00 appears8 times without any material event in those selections. Both top3 lists miss the May?July2026 sustained 1413.01 rise, while count ranking catches three material1408.00 events missed by rate-increase ranking. Union of top3 lists uses5.94 tracts average, captures27.8% cases and19/73 events; not a fair fixed3 comparison.

Direct3month:416 forecasts,13 origins,36 material windows (>=6 cases AND>=6 total-rate units). Top3 count volume23.4%,event4/36. Regression increase-count8/36 versus baseline9/36; rate increase both7/36. Five nonoverlap origins: regression rate increase2/14 events versus baseline3/14. Overlapping windows not unique cases. Excluding uncertain denominators monthly regression/baseline rate increase both10/67 events. Findings support distinct views but not reliable surge detection or ML superiority.

Verification: all source/spec hashes preserved; independent verifier reconstructed1,588 nonempty selections,checked pooledmetrics/units/samplecounts/eventdefinitions; plot visually reviewed. Report documents ties,reference timing,threshold sensitivity,size groups,recurrence,cost of union and limits. Next: investigate repeatedly high-ranked small changes/false warnings and sustained missed onsets before changing model objective; prospective data needed. Do not recommend interventions or infer capacity from directory.


## ExportV2.json reviewed - November 11, 2026

Actual user-supplied OpenAPI reviewed and preserved at data/lead_acquisition/211_export_v2_openapi.json with structured review output/acquired_leads/211_export_v2_schema_review.json. Confirms useful provider-directory fields and no historical help-request endpoint in this definition. Next authorized portal operation to try is /filters/data-owners; user can share response body without key to identify CT owner. Then discover actual service-area locality values and export /organizations using service-area rather than solely office-location filters. Requires authorized Api-Key header; no credential configured, live call or account operation performed. No extra data/records acquired from examples.


## Actual county 211 export acquired - November 11, 2026

User provided Detail_Report.pdf, then clarified New Haven County. Initial read had earlier all-ZIP version; subsequent read/render confirmed file changed at same path. Latest file explicitly FOR COUNTIES: New Haven, CT, Nov11 2025?Nov10 2026. Archived county copy and hash in data/lead_acquisition/211_new_haven_county_2025-11-11_to_2026-11-10.pdf and source JSON. Entire-page overview plus housing/utilities rendered and inspected. Extracted 227 percentages across13 top-level categories and subcategory share/UNMET rows to output/acquired_leads/211_new_haven_county_report_extract.json; bounds and rounded values retained. Findings in211_COUNTY_REPORT_FINDINGS.md.

Housing27.8% top-level; rent assistance11.3% within housing; rent assistance UNMET79% source label, not causal/outcome conclusion. Printed calls260132/requests513167 preserved but NOT used as county denominators: scope unconfirmed and scale close to earlier all-area snapshot. County label itself confirmed. Snapshot not month series/city/tract data. Next small test: one complete calendar month, New Haven city orZIP, count display ifavailable; verify geographic change alters headline counters and export counts before commissioning many reports. No model refit, intervention suggestion or API access.


## October 2026 county 211 PDF processed - November 11, 2026

Detail_Report_Oct26.pdf confirmed New HavenCounty Oct1?31,2026,15pages(lastblank). Archived hashed original and source/text records. New reusable Python/pymupdf extractor scripts/extract_211_detail_report.py takes a PDF path; validates repeated date/geography/header,13categories,unique keys,retains<1bounds/rounded0,no derivedcounts. Produced227percentage observations at output/acquired_leads/211_county_2026-10-01_to_2026-10-31_extract.json. Housing page visually inspected; dates/rowcount/rentunmet88checked. Housing24.5%,rentwithin11.7%,rentUNMET88%,utilities4.1%. Headline25652calls/60937requests transcribedonly,scopeunverified.

Monthly export works but remains county-level and percentages-only. No exact category counts or history yet; no modelchange. Next verify count-display export/table/hover and smallergeography before requestingbulkmonths. Do not interpretOct88vsannual79asmonthtrend:overlappingwindows. OneOctobservation postdates existingSep2026labels. Findings appended211_COUNTY_REPORT_FINDINGS.md.


## Count report and requested automated collector - November 11, 2026

User supplied Detail_Report_Oct26_count.pdf and asked for an agent instead of manual monthly collection, and whether data is tract-level. Count report verified by text/render: NewHavenCounty Oct1?31,2026.13categories sum17363; housing4256,rent498,utilities709,landlordtenant271,disconnection40. Header60937 is a different counter; do not use to derive county shares. Employment subtotal1571 versus1573 parent flagged without correction. UNMET88% remains rounded, no unmetcounts inferred. County data cannot locate city/tract distress; no tract output verified. ZIP/town potential is not tract coverage.

Built scripts/parse_211_report.py (reusable count/percent parser/archive), scripts/collect_211_reports.py (resumable browser queue, config validation/quarantine/fresh context), scripts/probe_211_browser.py, scripts/verify_211_collector.py,211_collector_config.json and211_COLLECTOR_README.md. Parser imported227measurements into output/211_collector/parsed and preserved PDF in data/211_collector/reports. Offline checks pass real figures,totalreconciliation,source discrepancy,leap-year dates,wrong-date/geography/mode rejection. Proposed Jan2023?Oct2026 queue46months,1complete45pending; source historical availability not established.

Installed playwright1.65.0,greenlet3.5.6,PyMuPDF1.28.2 in projectvenv; optional requirements-211-collector.txt pinned. Initial unpinned PyMuPDF2.1 build cancelled, then pinned workingversion installed. No existing browserprofile accessed. Actual new unsigned-in Edge headless probe got403 Cloudflare challenge and stopped. Live adapter selectors UNCONFIGURED and disabled: not an end-to-end working live collector yet; no extra months autoacquired. Do not claim automated collection succeeded. Next user-operated one-time command .venv/Scripts/python.exe scripts/collect_211_reports.py --inspect --headed --manual-setup opens freshpublicbrowser, allows humanverification/filtersetup,then saves publicHTML/controlinventory. Configure/verify actual date/apply/export selectors from that; one live month beforebatch. No challengebypass,noauthstorage,noexternaloutreach,nojobscheduled. If challengepersists publisherexport stillneeded.


November 11, 2026: User requested Chrome instead of Edge for collector setup. Changed config browser_channel and script fallback to chrome; updated collector README. Config validated. No new browser launched or Cloudflare success claimed. Rerun existing --inspect --headed --manual-setup command after closing old setup/browser.


## GitHub preparation and 211 request sent by user - November 11, 2026

User reports they sent the aggregate 211 request themselves; agent did not send external messages. User asked for GitHub walkthrough. Inspected localGit: main branch, origin https://github.com/lmas2019/Final-project---eviction.git, no commits. Read-only remote ls-remote succeeded with no branchrefs. Commit identity not configured. Found169stagedfiles including~200MBrawACSdownloads. Updated .gitignore to exclude data/output/tmp,env/key/localeditorconfig; removed stageddata/output/workspacefile with git rm --cached preserving localfiles. Preserved18public acquisition request recipes in config/public_data_requests withREADME, so ignoringdata does not lose these recipes. AddedGITHUB_SETUP.md tailored to existingremote/emptyhistory. No commit/push performed; user needs repo-local author name/email then gitadd/commit/push. Sourcecode/plans/rootresultsreports included; rawdatasets/generatedplots remainlocal and needseparatebackup/reacquisition.


## Project relocated outside OneDrive - November 11, 2026

Current working project is C:\Users\lisas\Projects\Final project - eviction. User explicitly authorized the move. Copied605 source/data/results files (1,436,296,496bytes), allSHA256matches. Excluded original .venv,.uv-cache,.mplconfig,tmp,__pycache__. Fullrawdata andexperimentoutputs preserved. Original filecopy stalled on OneDrive cloudtimeout in unused Git objects; safely stopped onlytaskrobocopy and cloned allreachable Git refs via gitclone--mirror--no-local, retained originalconfig, rebuiltindex with mixedreset. Git HEAD and allshow-ref outputs matchsource, fsckpasses. TemporarypartialGitcopy toberemovedafterverification.

Rebuilt .venv with uv and pinned requirements plus requirements-211-collector;coreimports and sys.prefixverifiednewpath. Collector verification andplanningrankings verification pass. No Cloudflareproblem solvedbythismove. GITHUB_SETUP and RELOCATION.md updated. No commit/push made for relocationdocs. Agent session stillassociatedoldfolder until useropensnewfolder; futuretools must use newworkingdirectory. Data nowoutsideOneDrive andGitignored;separatebackupneededifdesired.


## November 12, 2026: ZIP-filtered 211 POST verified in user browser; direct probe blocked

The user successfully downloaded September 1?30, 2026 counts for ZIP 06716. The actual form POST to https://ct.211counts.org/dashBoard/downloadPdf uses id={"ids":["6741"]}, type=Z, timeIntervalId=0, fromDate=Sep 1, 2026, toDate=Sep 30, 2026, categoryId=0, centerId=35, viewAs=count, empty sourceType and identifierCategory, and methodOfContacts={}. Internal identifier 6741 is associated with ZIP 06716 in this observed request; do not infer identifiers for other ZIPs.

An exact form-payload direct POST from this environment returned HTTP 403, Cf-Mitigated: challenge, and HTML rather than a PDF. Evidence is in data/211_direct_post_probe/result.json and response.html. No cookies, credentials, or personal browser state were accessed. No new PDF or ZIP-month observations were acquired by this probe. This result establishes a direct-access barrier, not a failure of the user-provided payload.

Next route: a user-run, same-origin browser collection helper in the already accessible dashboard, or provider bulk export. First test one known ZIP/month and validate returned PDF geography/dates/count mode; then obtain the ZIP identifier lookup from dashboard network traffic and add paced, resumable collection. Do not request browser cookies or a full HAR. The current pilot is New Haven city tracts, so prioritize overlapping ZIPs before expanding to all 79 county ZIPs. Keep ZIP observations separate from tract counts.


## November 12: user-run single-report browser helper prepared

Added scripts/211_browser_download_helper.js and 211_BROWSER_DOWNLOAD_HELPER.md. User runs it in the working public dashboard Console, then clicks one test download. Same-origin POST uses verified internal ZIP ID 6741 and September 2026 count payload. Validates HTTP status and PDF signature, stops on failure, no retries, no credential export. Live execution and PDF content verification remain pending; no bulk collection claimed. Next gate is checking downloaded PDF against known ZIP/date/count reference, then obtaining verified ZIP lookup and implementing paced resumable queue.


## November 12: browser-assisted ZIP report download succeeded and validated

Initial same-origin fetch received 403. User used normal site download, completed interactive bot verification, then reran helper successfully. Downloaded 211_ZIP06716_2026-09_count_TEST.pdf matches the original ZIP report across all 15 pages after whitespace normalization: ZIP 06716, September 1?30 2026, total 92, housing 12, rent 2, landlord/tenant 2, utilities 5. Raw file archived under data/211_collector/reports; verification JSON saved under output/211_collector/browser_test_06716_2026_09_validation.json. This establishes one successful browser download, not stable unattended access. Next: small paced multi-month trial for known ZIP; obtain actual ZIP identifier lookup before county-wide collection. Pause on 403 and require user-operated verification.


## November 12: paced ZIP three-month trial ready for user

Added scripts/211_browser_batch_helper.js: ZIP 06716 only, June/July/August 2026, five-second spacing, one file confirmation per request, persistent browser-local progress, hashes and exportable JSON manifest. Stops on HTTP/non-PDF errors, supports manual resume, skips user-confirmed files. Saved status does not mean PDF contents verified. Mock Chrome test passed calendar-date payloads, reload recovery, confirmation gate, 403 stop and successful resume without duplicate confirmed jobs, final manifest export. No live batch requests or new monthly observations acquired yet. User instructions appended to 211_BROWSER_DOWNLOAD_HELPER.md. Next: user-run trial, validate three actual PDFs, acquire dashboard ZIP-ID mapping.


## November 12: all three trial downloads received and validated

User supplied June, July, August and September 2026 ZIP 06716 PDFs. All four archived and parsed; full-month dates, geography, count mode, top-category totals checked; distinct SHA256 for each file. Results saved in output/211_collector/zip06716_trial_summary.json. Batch helper queue only includes June/July/August, so all planned trial files have been received; user described a stall, but exact panel message and browser progress state are unknown. No additional requests expected after three files. Parser now handles wrapped date headings and source abbreviation Sept; all existing count/geography checks retained. Next obtain verified ZIP-ID lookup before broader geography; no additional ZIPs acquired.


## November 12: four ACS structural demographic measures acquired

User asked whether 211 contextual poverty, unemployment, education and rental-housing shares could help and requested sourcing. Official 2021 ACS B15003/B17001 downloads succeeded; combined with existing B23025/B25003 for all 32 pilot tracts. Four derived shares complete and in range, source MOEs retained, matching existing employment/renter cells. See STRUCTURAL_CONTEXT_ACQUISITION.md and output/structural_context/manifest.json. Script scripts/acquire_structural_context.py reproduces acquisition. Historical 2017-2021 vintage intentional; latest 2020-2024 not acquired or joined. No model changes. Treat as slow structural context and test incremental predictive value; newer context requires vintage/geography reconciliation and as-of dates.


## November 17, 2026 living project roadmap created

User requested a detailed start-to-finish analysis/development plan that stays updated. PROJECT_ROADMAP.md is the master execution tracker, with 12 phases, current evidence/status, task details, dependencies, completion criteria, immediate queue, optional extensions and dated decisions. PILOT_PLAN.md links to it while preserving historical notes. AGENT.md instructs future sessions to read and update it as plans change or steps execute. Verified prospective status read-only today, all six December 2026-May 2027 origins unissued. Course deadline/rubric and demonstration format await confirmation. A small ACS feature-comparison specification can proceed with existing inputs while 211 collection is deferred. Calendar dates beyond the registered prospective schedule remain to be set from the course deadline. Roadmap maintenance occurs in active sessions.

## November 17, 2026: resident housing-guide pilot built locally

User requested a pilot webpage following the bilingual conversation plan. housing-guide-pilot/dist/index.html, style.css and app.js implement responsive English/Spanish navigation, trigger selection, adaptive questions, editable need chips, directory filters, urgent contacts, source dates and call links. Text understanding uses clearly labeled bilingual pattern matching, not the planned full language-model processor. No transcript storage or external model calls. README.md records limitations. Browser tests in check.cjs passed English/Spanish legal routing, language switching, reset, mobile overflow and runtime checks; mobile-preview.png was inspected. Directory contains both newly checked public sources and explicitly older November 10-11 entries. Full provider, Spanish and community review remains pending.

Sites identity persisted in housing-guide-pilot/.openai/hosting.json. Remote workflow encountered network failure, then automatic approval review rejected remote source upload because building did not explicitly authorize publication/export. Do not bypass this rejection. No deployment is claimed; next user action is approval for private Sites upload/publication if desired. Local preview: http://127.0.0.1:8080 while retained server runs. Next development: robust language-model extraction/matching and evaluation; current pattern matching can misunderstand negation and corrections.


## November 18 background research synthesis

User requested existing work, starting assets, resources, literature and benchmarks. Saved BACKGROUND_RESEARCH_SUMMARY.md with verified primary links. Found direct MARTIAN tract-forecasting precedent and Washington University St. Louis/Milwaukee 211 descriptive studies, including reported two-week lead around the pandemic moratorium transition. Includes Urban ERAP, CTData, Eviction Lab and FEAT, plus local baseline/model results. Review is targeted rather than exhaustive. Roadmap review date and decision log updated. Next apply this evidence to the prespecified small feature comparison and geography/timing review.


## November 20, 2026 two core parts and conversational webpage roadmap

User clarified both the filing-pressure dashboard/maps and the needs-guided housing-support webpage are core parts. Updated PROJECT_ROADMAP.md purpose, scope, delivery requirements, immediate queue and Phase 11. Nine webpage steps cover journey analysis, verified knowledge base, matching/reference cases, frontier API/backend, grounded conversation, UI, bilingual evaluation, reviewed pilot and maintenance. Updated HOUSING_RESOURCE_WEBPAGE_PLAN.md with request flow and implementation sequence, and PROJECT_PROPOSAL.md with scope clarification. Existing local prototype retained as starting point. Provider/model choice and actual API integration remain pending. Next webpage action is review prototype/resource records and specify tool schema and paired evaluation cases.


## November 30 Dallas MARTIAN replication review

Read author PDF and verified ACS table shells. Saved DALLAS_MARTIAN_REPLICATION_PLAN.md and raw paper with source hash under data/literature/martian. Advertised GitHub repo API and main/master README returned 404. Missing local analogues include renter-specific B25013, zero/negative renter household income B25106, family-poverty/SSI-assistance B17015 and aligned metro sector employment. Paper uses 6-month sequences, two LSTM branches plus ACS MLP, count targets at 1/2/3 months, train-only min-max scaling, Adam/MSE and walk-forward evaluation. Exact architecture widths, fold dates and several settings remain unresolved. Updated roadmap Phase 6.2a. No new models fitted or indicators acquired in this methodology review. Next acquisition can proceed from three identified ACS tables and BLS metro history.


## November 30 manual 211 Excel template

User confirmed intended manual data is 211 ZIP requests. Created outputs/211_manual_entry_2026_11_30/211_six_month_data_entry.xlsx. Start here supplies first month (default Apr 2026, six-month window ends Sep) and up to 79 ZIPs. Data entry holds six rows per ZIP, 13 top categories plus selected housing/utility/financial subcategories, selected total, optional rent UNMET percent, channel filters, source/retrieval and review notes. Distinguishes blanks/zero, validates counts, checks complete category sums and duplicate ZIP-months. Separate example sheet uses four acquired 06716 reports. Formula sample and XLSX archive/error checks pass, setup preview visually inspected. Node artifact runtime returned exit 1 after successfully saving/rendering; independently verified delivered archive and cached formulas. No observations fabricated or model fit. Next import populated workbook with source PDFs and verify geography/date/counts before modeling.


## December 1, 2026 automated ZIP-area denominators verified

User asked to avoid manually collecting population. Official 2024 ACS B01003/B25003 summary downloads succeeded. output/zip_denominators/acs2024_zcta_denominators_national.csv has 33,772 ZCTAs; prefix06 extract has 289 convenience candidates. Sample06716 population16113, occupiedhouseholds6186, renterhouseholds724, all source MOEs retained. Period2020-2024 releasedJanuary29,2026, annual update not monthly observed populations. Raw national tables/hash metadata in data/zip_denominators. Match user ZIP list after correspondence review, retain missingmatches/uncertainty. Totalpopulation differs from211map adultpopulation. Manual entry can focus on request counts.


## December 1 remaining Dallas-method source acquisition completed

User supplied 211 workbook and asked to work on remaining sources. Preserved workbook unchanged under data/211_manual with hash metadata, scope inventory140 rows/24ZIPs (full audit pending). Missing ZIP explanation unconfirmed; workbook header layout simplified and counters stale. Added scripts/acquire_martian_inputs.py. Downloaded official2021 ACS B25013/B25106/B17015, combined eightcountfeatures for32tracts with no missing cells, retained MOEs and verified education sums/count bounds. Acquired10 BLS metroindustry series,118months each January2017-October2026, and metro unemployment January2017-September2026 with October2025 dash retainedmissing (116numeric/117rows). Normalizedfiles/rawhashes saved. MARTIAN_INPUT_ACQUISITION_RESULTS.md and roadmap updated. No model fit. Next geography/availability review, chronological sequence/fold specification and matchedinput benchmarks.


## December 1 ACS refresh and next-stage analysis completed

2025 one-year release confirmedOctober29;five-yearremainingproductsforthcoming, downloadprobe401. Acquired2024 five-year eightACS features32tracts and2025 citytenure/poverty tables. Officialtownrelation verifies recoded32GEOIDs;3cartographic geometryoverlapflags retained. scripts/refresh_acs_context.py. User211 normalized via actualheaders, 139rawcompleterows plus4recovered06716PDFrows=>143/144complete, missing06518AugustOther only. Fixed24ZIP housing2293Apr->3140Sep(+36.9%). All24samecodeZCTAmatches, geographicreviewpending. scripts/analyze_211_manual.py. Ran prespecifiedexploratory countscomparison with6month histories, releaseawareACS, baselines/ridge/forest/boosting. Full11labor version416rows13origins excludesJan-Jun26duemissingOct25unemployment; employment-onlysensitivity608rows19originscoversAprSep26. Validationselectedforest2021, RMSE2.657 vsbaseline2.611;top3increasecapture17/84 vs10/84. UpdatedACSforestRMSE2.756. AprSepselectedforestcapture6/33vsbaseline2/33,RMSE2.830vs2.735. ReportACS_REFRESH_AND_NEXT_ANALYSIS_RESULTS.md. No211predictorsfit becausegeography/outcomealignmentpending. Neuralarchitectureimplementationpending. Modelkeys/RMSE/timingverified,twofiguresinspected. Ratecomparisonusesfixed2021exposure;ZIPdenominators2024.


## December 1 county ZIP-area coverage explicitly verified

User asked to look up county ZIPs and compare. Downloaded official2020ZCTA/county relation forlegacy09009.41distinctnonblankZCTAs,24collected(allmatch),17missing:06418,06437,06443,06450,06451,06460,06461,06471,06472,06473,06477,06478,06483,06488,06492,06762,06770. Source includesoneunassignedcountyarea excluded. CollectedZCTAs59.4%ofsummedpopulation,73.0%ofsummedrenterhouseholds,notexactcountycoverage.06451crosscounty~99.83%landincounty. Reportedunavailable06501-09,06520-23no separateZCTA;211omissionreasonunknown. Saved41rowcomparisonCSV,17rowmissingCSV,summaryand NEW_HAVEN_COUNTY_ZIP_COVERAGE.md.79slottemplatecapacitydoesnotmean79Censusareas. Next countyZIPfilingoutcomealignment beyondexistingcity32tractmodels.


## December 1 user scope sequencing ? Dallas replication first

User explicitly chose to defer211 until completing the Dallas paper replication, then test it as an extra. Updated roadmapcurrentpriority/status/immediatequeue, replicationplanexecutionorder and AGENT.md. Preserve211data/audits. CurrentcompletedworkisACS/laboracquisition,sixmonthsequences,flatbenchmarks; neuralbranches/allhorizons/ablations/transfer/reportremain. Next verify intendedcountytractuniverse against32citytractsample and finalize implementationchoices, then implementMARTIAN. Webpageworkstreamcontinuesseparately.


## December 1 county verification step1 completed

User authorized #1only. FullTIGERcounty199tracts=198land+water09009990000(0cases). Expandedcity32by166, extracted198*81=16038filingrowsJan2020-Sep2026,no missingkeys/values/duplicates;partialOct2026excluded(lastupdateOct10). Extractedall8ACSfeaturesfor198landtractsfromboth2021and2024cachednationalfiles,MOEsretained,educationreconciled. Recodingofficiallycheckedby2020BGto2022town/regionrelation;one160m2minorregionfragment343101retained. Generalizedgeometryflags23arewater/simplificationdiagnostics. Zero2021rentersWallingford175501has7filings,2024renters16;retaincounts,197fixed2021rateeligible. Countyhas135NewHavenmetro+63WaterburyShelton;acquiredall11secondmetroseriesandregistry,bothunempOct2025missingpreserved. SavedCOUNTY_REPLICATION_SCOPE_AUDIT.md,output/county_replication_audit,scripts/audit_county_replication_scope.pyandacquire_county_labor_context.py. Roadmap+replicationplanmarkstep1complete. Next#2finalizearchitecture/folds/horizons/denominatorandlagchoices. No countyfit performed,211deferred.


## December 1 geography chosen from actual data compatibility

User asked for the resolution best supported by data. Adopt tract/month for current Dallas replication: direct filing outcomes and eight ACS measures for198countytracts, with metro labor context. Geography remains revisable; later211extension can assess ZIP filings or justifiedcrosswalk. Updated replicationplan,roadmap,AGENT guidance toremovefixedtractrequirement and explain evidence-basedchoice. Next remains modelarchitecture/fold/horizonspecification.


## December 1 step2 architecture finalized using recovered author repo

User found https://github.com/maryam-tabar/MARTIAN./blob/main/MARTIAN.py, trailingdotrepo. Archivedcommitd829db6b7e9eb35e50939434da5f169732d8ad41. SourceexactfilingLSTM16->8relu->4relu,laborLSTM16->8relu->1sigmoid,ACS8->16relu->8relu->1sigmoid,fusion6->1sigmoid,3557params. TensorFlow/Keras runtimeplannedx64Python3.12 available;TF2.22wheelexists,installandtensorverificationpendingstep3. Sourceimportsabsentmyutils/censusnames/data. ExactS2503_028restrictedincome<20k,notallburden;S1702_C02_018percentage,notcount. Verifiedmetadata2021/2024,derivedcodefeaturesfromdetailcells,subjectnumericvalidationpending. SSIratio undefined6old9newtracts;completecase192/189. JSONmartian_architecture_v1_spec and readableMARTIAN_ARCHITECTURE_SPECIFICATION.md finalized,output/martian_architecture_v1 dryrun verified5175primarypredrows3gaps9origins,8586employment-onlyrows15origins,planned5three-monthtestblocksMay25-Jul26. Paperhorizonreferstolatestobservation;with2monthfilingdelaygap1isprevious-monthnowcast,gap2issuemonth,gap3followingmonth. SourcefoldmetricsaveragepooledfoldRMSE/Spearman;specifiedreconstructionfoldpurgesandseeds. Prior32unitdraftsupersededbeforefinalization. No model fit performed. Next implementauthornetworkandruntimechecks;keep211deferred.


## December 1: step 3 implemented and verified

User authorized step 3. Added scripts/martian_network.py (exact author-compatible network, training-only scalers, release-aware county fold loader, fit with validation early stopping) and scripts/verify_martian_network.py. Created isolated .venv-martian-x64 outside OneDrive, added its Git ignore rule; installed TensorFlow 2.22.0/Keras 3.15.1 with Python 3.12.14. pip check passed, exact dependencies saved in requirements-martian-lock.txt. Host reports ARM64; runtime uses Windows AMD64 packages successfully.

Acceptance checks passed on May 2025 gap-1 fold (4,800 train / 576 validation / 576 test rows). Network parameters 3,557 primary / 3,493 employment-only. Archived author function forward outputs match with identical weights. All gradient tensors finite/connected; 100 updates on 32 training examples lower scaled batch MSE from 0.111566 to 0.094103. Two-epoch fit/validation callback path, sigmoid/inverse scaling, constant features, fixed-seed initialization and checkpoint reload pass. No held-out forecasts scored; smoke_test_only.keras is not a dashboard model. Later February 2026 gap-3 fold checks cover 2024 ACS and missing unemployment; see additional_fold_checks.json.

Read MARTIAN_IMPLEMENTATION_RESULTS.md and output/martian_implementation_v1/implementation_checks.json. Next is step 4: full walk-forward gaps 1/2/3 and matched benchmarks, followed by repeated seeds/ablations/spatial transfer. Keep the primary nowcast/forecast timing labels, missingness and exact ACS-definition limitations. 211 remains deferred.


## December 1: step 4 evaluation started (completion pending)

User authorized the full chronological comparison. scripts/evaluate_martian_step4.py locks seed1710 and the step2 architecture/folds, evaluating ten methods on primary11 and employment-only10 inputs at all3 gaps. Planned total270 nonempty method/fold jobs and137610 predictions. Repeated seeds/ablations remain step5. Output is output/martian_step4_v1, with per-job complete.json/predictions/checkpoints for safe resumption. Final aggregation: run evaluate_martian_step4.py --summarize-only AFTER workers finish; then verify_martian_step4.py and report_martian_step4.py. Do not claim completion until independent_verification.json passes.

scripts/run_martian_step4_worker.py can run disjoint --models groups (and optional --sensitivity) concurrently. Avoid overlapping jobs. Reduced concurrency after machine memory/CPU pressure; some unfinished fits were stopped, all completed jobs retained. scripts/martian_fold_cache.py vectorizes and caches fold inputs; exact equality of raw/scaled arrays, keys and scalers verified against original for May2025 primary and Feb2026 employment-only (fold_cache_equivalence.json). Worker uses this cache without changing the locked model/training code. A separate experiment confirmed steps_per_execution32 matches weights on a tiny fit, but it did not improve runtime and was NOT enabled for benchmark fits. Baseline ridge negative predictions retained and counted; no correction. Source12 hashes matched.


### Step 4 interim findings (remaining jobs still running)

All12 primary MARTIAN folds/gaps completed. Author mean-fold RMSE: gap1 1.8522 (trailing6 1.8812, boosting1.8397), gap2 1.8357 (trailing6 1.8583, boosting1.8108), gap3 1.8403 (trailing6 1.8311, boosting1.8476). Gap3 is following-month forecast; no clear improvement over simple average. MARTIAN primary top3 increase-event recall is0 at all3 gaps under illustrative2cases AND2per1000 threshold. This is conditional on the event definition: tiny denominators dominate the lists, and one filing in8estimatedrenters does not qualify as a2caseevent. Example09009180602 ACS2021renters8 MOE16; ACS2024renters122 MOE76, unpublished at May2025issue. Saved audit script keeps rankings fixed and adds uncertainty context.

Real memory pressure reached98%; reduced to two active neural groups (MARTIAN and single_LSTM). MLP has10/27 completed jobs and is queued. Updated scripts/finish_martian_step4.py automatically resumes remaining MLP jobs when fewer than two neural groups are active, then runs aggregation/independent verification/shortlist audit/report only after270jobs. Current live monitor was relaunched after updating its queue logic. Existing completed jobs remain reusable; some incomplete fits restarted to relieve memory.

Later workers use a data-loader private pool of2 after a20epoch observed-data equality check returned exactly identical weights/losses/predictions. Grouped execution and LSTM unrolling were tested but not adopted. Verify scripts for cached arrays and threadpool behavior are saved. Main locked network and evaluation code remain unchanged. Future report should note training rows all use old ACS, with2024firstappearing in validation/test; fixed-vintage sensitivity and intermediate ACS releases are follow-ups. Do not claim all of step4 complete until independent_verification.json passes.


## December 1: step 4 complete

The full first-seed chronological comparison completed and passed independent verification. Current results, limitations and next actions are summarized at the front of this handover and in MARTIAN_STEP4_EVALUATION_RESULTS.md. Roadmap and replication plan now mark step 4 complete and step 5 next. All 270 jobs / 137,610 predictions are retained; no 211 integration, outcome correction or dashboard deployment was performed in this step.


## December 7: denominator/alert checks complete

Completed the user-selected short analysis stage and updated the current-status section, roadmap and Dallas plan. Independent checks passed; model forecasts and the original comparison were preserved. New annual renter exposure acquisition, ranking/threshold sensitivities, uncertainty audit and tradeoff figure are documented in DENOMINATOR_ALERT_REVIEW_RESULTS.md. Further neural seeds/ablations/transfer were intentionally deferred per the user's scope choice.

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
