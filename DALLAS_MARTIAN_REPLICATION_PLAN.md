# Dallas MARTIAN methodology and replication checklist

December 1 implementation update. The user located the correct author repository, https://github.com/maryam-tabar/MARTIAN. (trailing period). MARTIAN_ARCHITECTURE_SPECIFICATION.md and martian_architecture_v1_spec.json finalize the architecture from that source. Missing myutils preprocessing and exact ACS subject-table validation remain reconstruction details. Earlier unavailable-repository notes below describe the originally printed URL.


Reviewed November 30, 2026. Acquisition update December 1, 2026 is in MARTIAN_INPUT_ACQUISITION_RESULTS.md. All three missing ACS tables and eleven labor series are now acquired. Remaining review includes publication timing, geography continuity, a source unemployment gap and sequence design. This plan concerns Part 1, eviction-filing pressure forecasting. The authors' paper is Forecasting the Number of Tenants At-Risk of Formal Eviction, IJCAI 2022, by Tabar and colleagues. Public author copy https://pike.psu.edu/publications/ijcai22.pdf. Publisher link https://www.ijcai.org/proceedings/2022/0719.pdf. Source PDF and retrieval metadata are archived under data/literature/martian/.

## Replication scope

Two possible scopes should be identified in the experiment record. Reproducing the Dallas results requires the original study data, preprocessing, splits and implementation. Applying the architecture to New Haven is a local methodological replication with a different sample. The practical starting scope proposed here is the New Haven adaptation. Full Dallas numerical reproduction remains conditional on authors' artifacts becoming accessible.

The advertised code URL https://github.com/maryam-tabar/MARTIAN currently returns 404 through the GitHub repository API and both main/master README requests. This does not establish whether the repository was removed, renamed or made private. No author contact has been made. Record and disclose reconstructed implementation choices.

## Method described in the paper

The model predicts a tract's monthly filing count at horizons of one, two and three months. It uses six-month histories of filings and metro labor indicators, plus eight ACS counts. Two LSTM branches process the histories, with two dense layers after each. An MLP processes ACS context. The three outputs are concatenated and fed to a prediction layer.

The reported experiment uses 529 Dallas tracts, training-only min-max scaling of inputs and target, chronological walk-forward evaluation with a three-month window, MSE loss, Adam at 0.0002, batch size 32, up to 200 epochs and early stopping patience 10. Table 2 reports one-month RMSE 4.383 cases and Spearman 0.697. Exact fold dates, network widths, validation-monitor details and other implementation choices need resolution before claiming exact replication.

## Acquisition checklist

| Data requirement | Existing project assets | Action to complete |
|---|---|---|
| Monthly tract filing counts and stable geometry | 32 city tracts and historical counts acquired | Verify complete months, source coverage, geography vintage and release delay. Retain original counts as targets. |
| Six preceding available filing observations for each example | Filing panel can supply histories | Build contiguous six-month sequences for every forecast, documenting gaps and outcome availability. |
| Metro unemployment rate | City unemployment already acquired | Acquire a matching historical metro series and document geographic definitions and releases. |
| Metro monthly industry employment | No aligned ten-sector history established in this review | Acquire BLS CES histories for the ten sectors listed below, with units, revisions, seasonal-adjustment convention and area definitions. |
| Eight tract ACS counts | Some compatible source tables held | Complete the exact count definitions below, retain MOEs and releases, and check every geography join. |
| Original Dallas input data | Unsecured | Pursue public CPAL data documentation or author artifacts if exact Dallas reproduction is chosen. |
| Original model code, splits and settings | Advertised repository unavailable | Locate a replacement public archive or request artifacts with user-authorized outreach. Otherwise record reimplementation details. |

BLS New Haven regional data and the publication-structure list confirm a route to local sector series. Their full historical coverage and compatibility still need inspection.

- https://www.bls.gov/regions/northeast/ct_newhaven_msa.htm
- https://www.bls.gov/sae/additional-resources/list-of-published-state-and-metropolitan-area-series/connecticut.htm

The ten employment groups are mining/logging/construction, manufacturing, trade/transportation/utilities, information, financial activities, professional/business services, education/health services, leisure/hospitality, other services and government. Use employment levels for the initial replication. Keep the metro labor vector shared across its tracts and retain that geographic scope in metadata. A current summary PDF confirms published categories but supplies insufficient history for training by itself.

## ACS feature crosswalk to implement

The following are 2021 table-shell matches checked against our locally retained official Census dictionary. Final mapping should be checked against the authors' released data/code if obtained. Paper wording about householder income needs attention because the identified Census cell describes household income.

| Required count | Candidate official cells | Local work required |
|---|---|---|
| Renter-occupied units | B25003_003E | Already held. |
| Renter units with housing cost share at least 30% | Sum B25070_007E through 010E | Underlying table held. Preserve threshold and count form. |
| Renter units with zero/negative household income | B25106_045E | Acquire table and clarify paper's householder/household wording. |
| Below-poverty families receiving SSI and/or cash public assistance | B17015_005E + 008E + 013E + 016E + 020E + 023E | Acquire table, verify label hierarchy and retain family universe. |
| Renter householder below high-school completion | B25013_008E | Acquire renter-specific education table. |
| Renter householder high-school graduate/equivalent | B25013_009E | Acquire. |
| Renter householder some college/associate degree | B25013_010E | Acquire. |
| Renter householder bachelor's degree or higher | B25013_011E | Acquire. |

Our acquired B15003 describes all adults age 25+. It provides broader education context and a different universe from the four renter-householder counts above. Existing household poverty, person poverty and benefit-enrollment measures also have different definitions from the paper's family-assistance feature. Preserve original counts for methodological matching and document any share-based sensitivity experiment separately.

Official table-shell source already held in data/access_audit/acs2021_shells.txt, from https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/documentation/ACS20215YR_Table_Shells.txt. Confirm cells and availability again for any different ACS vintage.

## Analysis and implementation sequence

### 1. Register the local experiment

Choose city-only or a broader Connecticut training universe. The existing 32 city tracts are much fewer than the paper's 529. Start with a city feasibility run and decide whether broader coverage is warranted using validation evidence and acquisition feasibility. Record count targets, horizon convention, history length, sources, preprocessing, search space and metrics before comparing new models. Existing inspected outcomes support exploratory follow-up. Identify future untouched dates where feasible.

### 2. Audit coverage and prepare source snapshots

Inventory held files and download the missing ACS tables and BLS series. Confirm geographic continuity, missing/suppressed values, nonnegative counts and calendar consistency. Reuse public aggregate counts with their publisher's cleaning documentation. If Dallas record-level preprocessing is part of exact reproduction, document how commercial cases and duplicate records were removed. Review any need for access to raw person-level records against the aggregate project scope.

### 3. Build dated input sequences

For each tract and forecast origin, construct a six-row filing sequence, a six-row labor-feature sequence and an eight-value ACS vector available on that date. Store the label month for each horizon. Use only training labels already available at fitting. Fit each scaler on training rows and inverse-transform predictions before scoring.

Example with complete filings only through July at a September 1 origin, a six-month filing sequence can cover February-July. The September target is then two calendar steps after the last observed filing month. Record both the issue-date lead and latest-observation gap so a delayed-source forecast is described accurately. Labor indicators have their own release dates and may end at a different observed month.

### 4. Specify chronological folds

Construct walk-forward training/validation/test folds. Resolve the paper's three-month-window interpretation and exact dates from authors' artifacts if possible. If unavailable, state our fold lengths and shifts as adaptation choices. A six-month input history and a three-month evaluation window refer to different parts of the design. Keep tuning and early stopping inside each training/validation fold and account for labels available at each origin.

### 5. Establish matched-input benchmarks

Run latest-available, trailing-three/six-month and seasonal baselines, then existing OLS/ridge. Add a random forest and a boosting model using the same eligible rows and flattened sequence inputs. These are proposed incremental implementation stages. A full reproduction would include the paper's larger benchmark set, which also contains support-vector methods, LightGBM, MLP, LSTM, GRU and TabNet. Record exact libraries and versions.

### 6. Implement the three-branch neural model

Create separate recurrent branches for filings and employment, plus a static ACS branch, then combine them into the count prediction. Use the reported training settings as starting configuration. Resolve or document hidden widths, activations, dropout, output activation, initialization, stopping metric, checkpoint restoration, seeds and horizon-specific training. Log training and validation loss, epoch counts and runtime. Use several recorded seeds to assess variability.

### 7. Score original-unit predictions

Compute count RMSE and Spearman rank correlation per test origin and horizon, then summarize across folds. Declare tie/constant-prediction handling. Report seed variation and paired differences to the strongest matched baseline. For our planning objectives also calculate filing rates using fixed renter exposure, rate MAE, small-tract performance and emerging-increase recall. Record raw negative predictions and any clipping rule. Compare published Dallas scores only within the corresponding scale and experimental setting.

### 8. Run ablations and geographic transfer checks

Remove filing history, labor data and ACS context in turn and refit using the same comparisons. This measures the value of each branch. For geographic transfer, hold out tracts throughout training and score their future outcomes. Prefer geography/training-only strata when creating our held-out groups. The paper balanced groups using total filing statistics, and the time span used for that balancing needs clarification to avoid outcome-informed split construction.

### 9. Examine practical warning performance

Review missed increases, persistent high forecasts, rank repetition and sensitivity to small renter denominators. Determine whether complexity improves the user-selected rate-based watchlists and observed indicator interpretation. The paper's aggregate rank score addresses count ordering. Our emerging-increase objective needs its own evaluation.

### 10. Document and integrate the chosen result

Write a comparison report recording acquisition gaps, deviations from the paper, timings, performance and resource requirements. Keep a saved evaluation snapshot for review. Adopt a model for a new dashboard version only after comparing evidence with the user. Any changes to the existing prospective experiment require an explicit new version and timing plan.

## Current execution order ? December 1, 2026

The user chose to finish the Dallas replication before considering 211 as an added predictor. Data acquisition and initial flat-sequence benchmark runs are documented in MARTIAN_INPUT_ACQUISITION_RESULTS.md and ACS_REFRESH_AND_NEXT_ANALYSIS_RESULTS.md.

1. Completed December 1. Verified New Haven County frame and prepared 198 land-containing tracts, expanding by 166 from the city sample. Both ACS vintages and both metro labor contexts are held. See COUNTY_REPLICATION_SCOPE_AUDIT.md for coverage and rate-denominator exceptions.
2. Completed December 1. Author-source architecture, exact listed variable definitions, timing, folds, training, benchmarks and reconstruction choices are recorded in MARTIAN_ARCHITECTURE_SPECIFICATION.md and martian_architecture_v1_spec.json. Data/fold dry run passes. Actual neural execution is step3.
3. Completed December 1. Implemented the two LSTM branches, ACS MLP, fusion, training-only scalers and fold loader in scripts/martian_network.py. Runtime, author-function parity, gradient, learning, fitting and save/reload checks passed. See MARTIAN_IMPLEMENTATION_RESULTS.md. Step 4 evaluation is now complete; see MARTIAN_STEP4_EVALUATION_RESULTS.md.
4. Completed December 1. Evaluated gaps 1/2/3 at seed 1710 against all nine agreed minimum benchmarks, with primary and employment-only inputs: 270 jobs and 137,610 saved predictions. Independent source/key/timing/metric verification passed. See MARTIAN_STEP4_EVALUATION_RESULTS.md. Gap 1 is a prior-month nowcast; gap 3 is the following-month forecast.
5. Denominator/alert review completed December 7 (DENOMINATOR_ALERT_REVIEW_RESULTS.md); user deferred further neural training for this session. Next specify any revised exposure/event protocol, then run the remaining predefined seeds, paired branch ablations and geographic transfer checks. Preserve step4 and use common eligible cohorts for comparisons. Direct numeric subject-table validation and broader ACS-feature vintage sensitivities remain pending.
6. Produce a replication report and review model integration into the filing-pressure dashboard.
7. After that milestone, design a separate incremental-value experiment incorporating 211 with explicit geography and timing alignment.

The acquired 211 workbook, PDFs and county coverage audit are retained for step 7. Their missing ZIPs do not hold up the core filing/labor/ACS replication. Provider/model integration for the housing-support resource webpage continues under its own core workstream.


## Geographic resolution decision ? December 1, 2026

The user asked to choose the resolution best supported by the available data. Use census tract/month for the current Dallas-method replication because the acquired filing outcomes and all eight ACS measures match directly for the county's 198 study tracts. Metro employment is linked as regional context. This also follows the paper's original spatial unit.

Geographic resolution is an implementation choice driven by source compatibility. It can change when suitable inputs justify a different unit. For the later 211 extension, review ZIP-level filing availability and compare a ZIP-based experiment with a justified tract/ZIP linkage. The existing 211 observations remain at their recorded ZIP geography. The public-facing description should use ordinary terms such as census tracts or local areas; detailed geographic exclusions belong in the methods.
