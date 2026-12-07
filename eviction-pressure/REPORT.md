# Estimating hotspots of eviction-filing pressure in New Haven

**Part 1 of "Predicting eviction-filing pressure in New Haven and enhancing access to support"** (CPSC 1710, Fall 2026).
Part 2, the housing-resource navigator, is described in [our collaborator's report](../resource-navigator/REPORT.md).

- **Code:** [`scripts/`](../scripts/), with [setup and reproduction notes](#5-reproducing-the-analysis).
- **Status, December 7, 2026:** retrospective research prototype. First-seed comparison, denominator/alert review and primary nowcast robustness snapshot complete; other horizons remain pending. No operational alerts issued.

## Summary

We built a pipeline to estimate monthly eviction-filing pressure across census tracts in legacy New Haven County. The intended users are housing-support professionals deciding where to investigate sustained pressure and emerging increases. The project compares simple filing-history forecasts, tree models and MARTIAN, a neural model developed for Dallas that combines filing history, regional labor indicators and neighborhood characteristics.

The first-seed comparison did **not establish a consistent advantage for the more complex model**. For the following-month target, the six-month historical average had mean-fold RMSE **1.831**, versus **1.840** for MARTIAN, and lower mean absolute error (**1.205 versus 1.267 filings per tract/month**). Results depend on horizon and metric. We also found that uncertain renter-household estimates can dominate rate-based hotspot lists: updating one tract's denominator changed the same forecast from about **82 to 8.5 filings per 1,000 renter households**.

The contribution so far is a reproducible local comparison and an audit of what a hotspot ranking actually measures. Completed primary nowcast checks show substantial initialization sensitivity and favor the six-month baseline on held-out tracts. Following-month robustness checks remain incomplete, so the following-month results retain their first-seed qualification.

## 1. Introduction

### The problem

An observed eviction map shows where cases have been filed. Support organizations would also benefit from an indication of where pressure may rise before the next filing data arrive. That involves several distinct questions:

1. Where are many cases expected? This describes potential service volume.
2. Where are filings high relative to the number of renter households? This gives smaller areas visibility.
3. Where is an increase expected relative to recent history? This identifies possible emerging pressure, including areas outside the usual high-volume neighborhoods.

These questions can produce different rankings. A forecast of few cases can produce a very high rate when the estimated renter population is tiny. A model that predicts average counts reasonably well can still miss sudden increases.

### Our goal

Estimate filing pressure at a useful local scale, compare learned models with transparent baselines, and present counts, rates, changes and observed indicator context for professional review. We use tract/month for the core analysis because the acquired filings and ACS inputs join directly at that level. The later 211 extension has ZIP-level geography and requires separate alignment.

Filings are **cases**, not unique households, completed evictions or homelessness. The prototype does not estimate individual probabilities, infer why a particular household is struggling, or establish which intervention would help. Part 2 provides a separate route to housing resources.

## 2. Methods

### 2.1 Data and geography

| Input | Local implementation | Main qualification |
|---|---|---|
| Filing history | Saved Connecticut Eviction Tracking System aggregate data; 198 candidate tracts, January 2020-September 2026 | A complete row grid does not prove complete reporting/geocoding; revised snapshots are not historical as-of releases |
| Labor context | Ten monthly BLS employment sectors plus metro unemployment; New Haven and Waterbury-Shelton contexts | Regional signals shared by many tracts; October 2025 unemployment is missing |
| ACS structural inputs | Eight author-code variables, derived from official detailed tables, using 2017-2021 and 2020-2024 vintages | Annual five-year estimates, not monthly measurements; exact subject-table numeric agreement remains unverified |
| Rate denominators | Renter-occupied households; frozen 2021 estimates in the original benchmark, released-vintage estimates in the later audit | Survey uncertainty, zero estimates and vintage changes affect rates |

We verified historical tract identifiers against Census geographic relationships, including Connecticut's transition to planning-region county equivalents. The county study frame contains 198 candidate tracts. Undefined ACS percentage denominators leave **192 complete cases in the older vintage and 189 in the newer one**. Missing values are not replaced by zero. Source and geographic details are in the [county audit](../COUNTY_REPLICATION_SCOPE_AUDIT.md).

The eight ACS measures are renter households; four renter-householder education groups; renter households earning below $20,000 with housing costs at least 30% of income; renter households with zero/negative income; and the poverty percentage among families receiving SSI/cash assistance. Some are derived from detailed cells to match the authors' subject-table definitions. The [architecture specification](../MARTIAN_ARCHITECTURE_SPECIFICATION.md) records the exact identifiers and qualifications.

211 requests are excluded from this core replication. They are a proposed later incremental-value test, not a feature behind the reported scores.

### 2.2 What MARTIAN does

[MARTIAN](https://github.com/maryam-tabar/MARTIAN./blob/main/MARTIAN.py) is a three-input neural regression model from the Dallas study, [*Forecasting the Number of Tenants At-Risk of Formal Eviction*](https://www.ijcai.org/proceedings/2022/0719.pdf). Two LSTMs learn patterns in six-month histories, while a feed-forward network processes ACS context. Their representations combine into a single filing-count forecast.

```mermaid
flowchart LR
    F[Six monthly filing counts] --> FL[LSTM: 16 units]
    FL --> FD[Dense: 8 then 4]
    L[Six months of 11 labor indicators] --> LL[LSTM: 16 units]
    LL --> LD[Dense: 8 then 1]
    A[Eight ACS measures] --> AD[Dense: 16 then 8 then 1]
    FD --> C[Combine six values]
    LD --> C
    AD --> C
    C --> P[Sigmoid output]
    P --> I[Inverse scaling: expected filing count]
```

The primary network has **3,557 parameters**. Training uses Adam at learning rate 0.0002, mean squared error, batches of 32, at most 200 epochs, and validation early stopping with patience 10 and best-weight restoration. Input and target scaling use training data only. The sigmoid restricts forecasts to the training target range, which can limit predictions of unusually large increases.

We checked numerical agreement with the archived author function using identical weights and inputs. However, the authors' preprocessing helper, original datasets and environment are unavailable. This is a **New Haven methodological adaptation**, not an exact reproduction of the Dallas experiment.

### 2.3 Training, validation and testing

We used chronological, expanding training sets and three-month test blocks. The latest three eligible origins with outcomes available at the fit date provided validation for stopping and permitted tuning. Weights and scalers stayed fixed within each block while monthly input histories updated. No test outcome selected the first-seed architecture or stopping epoch.

Reporting delays matter. At a May 1 issue date, the last filing observation is March and the last labor observation is February under our assumed lags:

| Paper gap after the last observed filing month | Actual target from May 1 issuance |
|---|---|
| 1 | April: prior-month nowcast |
| 2 | May: issue-month forecast |
| 3 | June: following-month forecast |

Each prediction is compared with **one actual calendar month's count**. Moving averages are benchmarks or frozen increase references, not substitutes for actual outcomes.

The primary eleven-labor-feature comparison has **nine eligible issue months** within May 2025-July 2026: May-December 2025 and July 2026. Missing unemployment excludes January-June 2026. Each method has **1,725 predictions per horizon**, across four nonempty folds. The employment-only sensitivity covers all 15 origins, **2,862 predictions per horizon** and five nonempty folds. Comparisons between these input versions require matching dates and tracts.

These historical periods had already been examined during project development. Assumed publication lags and revised source files also limit the as-of reconstruction. Therefore this is exploratory retrospective evaluation, not a prospective trial.

### 2.4 Comparators

The comparisons presented here include last observation, trailing-three and trailing-six averages, same-target-month last year, random forest, histogram gradient boosting, a flat neural network, a single LSTM and MARTIAN. Methods share eligible test keys within each horizon/input version. These comparisons are complete at seed 1710; additional Dallas-paper comparators such as SVR, XGBoost, LightGBM, GRU and TabNet are not included.

### 2.5 Evaluating hotspots

Count RMSE emphasizes large errors; mean absolute error (MAE) measures average absolute misses. We report both pooled metrics and author-style mean nonempty-fold RMSE because unequal fold sizes can change rankings. Spearman correlation measures ranking agreement.

For planning, we separately examine sustained filing rates and expected increases above the latest available three-month filing mean, frozen at issuance. The original illustrative event requires at least two excess cases and two excess filings per 1,000 renters. Top-three lists are capacity-limited watchlists, not calibrated event probabilities or validated definitions of need. The later audit examines other thresholds without changing the locked forecasts.

## 3. Results

### 3.1 First-seed county comparison

![Following-month errors for nine methods; lower is better](docs/model_comparison.png)

**Primary input version, following-month target, seed 1710.** Errors are filings per tract/month. Each row uses the same 1,725 examples across nine issue months. Mean-fold RMSE weights nonempty folds equally; pooled RMSE and MAE weight examples equally.

| Method | Mean-fold RMSE | Pooled RMSE | MAE |
|---|---:|---:|---:|
| Six-month average | 1.831 | 1.856 | 1.205 |
| MARTIAN | 1.840 | 1.852 | 1.267 |
| Gradient boosting | 1.848 | 1.847 | 1.236 |
| Random forest | 1.874 | 1.853 | 1.242 |
| Single LSTM | 1.879 | 1.873 | 1.302 |
| Flat neural network | 1.920 | 1.909 | 1.306 |
| Three-month average | 1.927 | 1.967 | 1.257 |
| Last observation | 2.379 | 2.356 | 1.446 |
| Previous-year month | 2.538 | 2.602 | 1.578 |

The six-month average has the lowest **MAE at all three targets** and the lowest following-month mean-fold RMSE. Gradient boosting leads mean-fold RMSE for the prior-month nowcast and issue-month target. MARTIAN slightly improves mean-fold RMSE over the six-month baseline for those nearer targets (about 1.5% and 1.2%), but is about 0.5% worse for the following month. Its following-month pooled RMSE is slightly lower than the baseline's; gradient boosting's pooled RMSE is lower still. There is no consistent winner across metrics and horizons.

The completed run contains **270 method/fold jobs, 81 neural fits and 137,610 predictions** across both input versions and all horizons. Independent checks reconciled source outcomes, common keys, date alignment, missingness, metrics, output bounds and locked input hashes. See the [full evaluation](../MARTIAN_STEP4_EVALUATION_RESULTS.md).

### 3.2 Supplementary increase classifier

A separate logistic classifier tested whether next-month filings would exceed the frozen recent-history reference by at least two cases and two filings per 1,000 renters. On 544 examples across 32 city tracts, it achieved ROC AUC **0.604** and Brier score **0.1150**, versus **0.1165** for the pooled-frequency baseline. There were 73 observed events. A probability threshold of 0.5 produced no alerts.

This shows modest discrimination and a small probability-score improvement. It is a separate binary-event task; its scores cannot be directly compared with the county count-forecast errors. See the [event-classifier report](../EVENT_PROBABILITY_RESULTS_V1.md).

### 3.3 Geographic comparison: observed pressure and forecasts

![August 2026 county filing rates: observed outcomes, six-month average and MARTIAN](docs/county_following_month_rates.png)

*Latest eligible primary following-month issuance: July 1, 2026, forecasting August 2026. The three panels share one color scale, in filing cases per 1,000 renter households. They compare observed outcomes with the historical baseline and MARTIAN, without choosing a month based on favorable performance. This is one historical example; the full evaluation table summarizes performance across months.*

The map covers 189 of the 198 candidate county tracts. Gray marks unavailable comparison inputs, rather than low pressure. Hatching identifies 46 mapped tracts with fewer than 100 estimated renter households or a renter-estimate margin of error above 50%. Rates use the ACS 2020-2024 renter estimates published before the issue date. These display denominators differ from the frozen-2021 rate diagnostics in the original benchmark; case forecasts are unchanged. The hatching describes exposure uncertainty, not uncertainty in the forecasts.

[Mapped values](results/county_map_values.csv) and [source/selection record](results/county_map_manifest.json) accompany the figure. The comparison illustrates how two forecasts can produce different local patterns despite similar aggregate count errors; it does not establish reliable alerts or prevention effects.

### 3.4 Why rate rankings need an exposure audit

For tract 09009180602, the 2021 renter estimate was **8, with a 90% margin of error of 16**. A May 2025 nowcast of **0.659 cases** became **82.4 per 1,000**. An estimate of **78, with margin of error 59**, had already been published for that issue date; using it gives **8.45 per 1,000**, with the case forecast unchanged. The newer estimate is still highly uncertain. These overlapping five-year surveys do not establish actual annual population growth.

We acquired the intervening 2022/2023 renter estimates and compared released-vintage rates, count priority and exposure sensitivities. In the primary following-month MARTIAN review, released-rate top-three lists still selected only areas with fewer than 100 estimated renter households.

![Different ranking policies capture different kinds of observed excess](docs/capture_tradeoff.png)

| Top-three emerging-pressure rule | Observed excess cases captured | Observed proportional excess captured |
|---|---:|---:|
| Frozen 2021 rate | 0.17% | 1.67% |
| Released-vintage rate | 0.46% | 3.59% |
| Count priority | 6.33% | 2.21% |

These are mean monthly shares on a common comparison cohort. Case capture sums positive observed case excess; proportional capture uses excess per renter household. Both use the frozen recent-history reference. The tradeoff is descriptive: the audit does not validate a policy winner or justify excluding small areas.

Allowing abstention also matters. An illustrative gate of at least one expected excess case and two per 1,000 selected **two areas per month on average**, with none in **3/9 months**. Aggregate precision for the corresponding observed event was **33.3%**, versus **11.1%** for forced top-three lists, but mean event recall was only **2.16%**. With 26-39 qualifying areas per month, even perfect hindsight selection of three would average only **10.35% recall**. This illustrates a capacity constraint, not a proven alert policy. See the [denominator/alert review](../DENOMINATOR_ALERT_REVIEW_RESULTS.md).

### 3.5 Completed nowcast checks and remaining work

The verified snapshot at **4:24 pm Eastern on December 7, 2026** contains **101 of 306 completed jobs**. All **92 planned primary nowcast jobs** had finished, allowing complete repeat-seed, branch-removal and geographic-transfer comparisons for that horizon. Other completed fits belonged to incomplete groups and are not combined into partial scores. The [snapshot summaries and checks](results/nowcast_checks_2026_12_07/) preserve this cutoff as the background run continues.

**Scope matters:** these new results concern the **prior-month nowcast (paper gap 1)**, under the assumed filing delay. They do not establish the stability of the following-month forecasts in Section 3.1. The full replication is incomplete. The protocol remains frozen in [martian_step5_v1_spec.json](../martian_step5_v1_spec.json).

#### Initialization sensitivity

All three MARTIAN seeds use the same 1,725 tract-month examples, nine issue months and four nonempty folds. Errors are cases per tract/month. RMSE below is the equal-nonempty-fold average.

| Primary nowcast model | Mean-fold RMSE | MAE |
|---|---:|---:|
| Six-month average | 1.881 | 1.245 |
| MARTIAN, seed 1710 | 1.852 | 1.264 |
| MARTIAN, seed 1711 | 1.865 | 1.279 |
| MARTIAN, seed 1712 | 2.898 | 2.154 |

Across seeds, MARTIAN mean-fold RMSE is **2.205 with SD 0.600**, versus **1.881** for the six-month baseline. Two seeds modestly improve RMSE, but the third performs much worse; all three have higher MAE than the baseline. The apparent first-seed RMSE gain is sensitive to initialization. SD describes variation across these three runs, not a forecast interval or a formal significance test. We retain every seed.

#### Paired input-branch checks

Each branch removal uses the full model's eligible rows and is paired by seed. Positive differences mean higher error after removal. Removing a branch also changes model capacity and its fusion head, so this is an architectural comparison, not a causal explanation.

| Removed branch | Mean change in mean-fold RMSE | Mean change in MAE |
|---|---:|---:|
| Filing history | +0.441 | +0.345 |
| Regional labor | -0.001 | +0.014 |
| ACS context | +0.016 | +0.002 |

Removing filing history produces the largest average deterioration. ACS removal changes mean-fold RMSE only slightly; labor removal has a mixed effect across seeds. These results provide limited evidence of reliable incremental benefit from the contextual branches and do not identify an area's intervention needs.

#### Geographic transfer

The predeclared split assigns 99 candidate tracts to training and 99 to holdout. Missing-input exclusions leave **853 held-out tract-month examples across nine issue months**. Scaling, fitting and early stopping use training-side tracts only. Held-out tracts still supply their local filing histories as inputs, so this is transfer of labels across areas, not forecasting without any local history.

| Held-out nowcast model | Mean-fold RMSE | MAE |
|---|---:|---:|
| Six-month average | 1.813 | 1.210 |
| MARTIAN, seed 1710 | 1.844 | 1.287 |
| MARTIAN, seed 1711 | 1.836 | 1.302 |
| MARTIAN, seed 1712 | 2.975 | 2.318 |

The six-month average beats all three MARTIAN seeds on both metrics in this completed transfer check. MARTIAN's mean-fold RMSE across seeds is **2.218 with SD 0.656**. The baseline also has the lowest mean-fold RMSE and MAE among the historical, tree and neural transfer comparators in the snapshot. This is a finding about the tested nowcast sample, not proof of performance in a new city or future period.

#### Verification and unfinished work

Checks reconcile source outcomes, identical comparison keys, training/validation label dates, held-out-area exclusion, neural bounds, best epochs and unchanged source hashes. A separate calculation independently reproduces saved errors and seed summaries. These checks validate this snapshot's computation; they do not constitute prospective validation.

| Remaining check | Status at this snapshot |
|---|---|
| Issue-month and following-month repeated seeds, branch removals and geographic transfer | Incomplete; retain first-seed results for these targets |
| Employment-only repeated seeds and fixed-2021 ACS sensitivity | Incomplete |
| Direct ACS subject-table numeric agreement | Unresolved: official API returned Missing Key HTML; authorized access or official exports still needed |

The registered run plans 306 new jobs including 222 neural fits, retaining the original training/stopping settings. Only MARTIAN receives new temporal repeat seeds; the other temporal benchmarks remain at their original seed. Broader annual vintages for all eight ACS features remain outside this run. The presentation/report can use the completed evidence now, while recording remaining checks as continuation work. No best-seed selection, bias correction or production policy is introduced.

## 4. Discussion

### What we learned

- **Simple baselines are strong.** The historical average is competitive with, and often better than, learned models. A more complex architecture is not itself evidence of better support planning.
- **A hotspot needs a definition.** Expected volume, proportional pressure and an emerging increase describe different priorities. Both high-burden and newly increasing areas deserve visibility.
- **The denominator is part of the analysis.** A dramatic rate can reflect an uncertain or stale estimate. Counts, denominator vintage, margins of error and missingness must appear beside rates.
- **A ranked list is not three predicted events.** A fixed list always fills its slots; an alert rule should be able to abstain. Expected counts are not event probabilities.
- **Source discipline matters.** Matching geography, defining what was available at issuance, preserving missing values and comparing identical keys are essential to interpreting model scores.

### Caveats

The evidence is retrospective, uses a short incomplete test calendar and repeatedly observes the same tracts. Labor inputs vary regionally rather than at tract level. Historical revisions and publication dates are not fully reconstructed. Only two ACS vintages feed the neural benchmark, creating a possible distribution shift when newer estimates enter validation/test inputs. Three nowcast seeds reveal initialization sensitivity, but do not resolve limited temporal coverage or establish following-month stability. Exact Dallas reproduction remains impossible with the unavailable original helper/data. No model has been shown to prevent eviction, improve referrals or measure unmet service capacity.

### Future work

Section 3.5 records the completed nowcast checks. Retain the current conclusions as preliminary and incorporate the remaining horizons when their complete groups pass verification; their completion need not delay this preliminary report. Next priorities are practitioner review of alert goals/capacity, reliable dated source snapshots, richer annual feature-vintage reconstruction, and a genuinely prospective evaluation. Exposure-aware count regression is an additional candidate, not an already tested result.

After the core replication milestone, assess whether ZIP-level 211 help-seeking adds predictive value on aligned observations. Help-seeking can signal distress while assistance may reduce later risk; the model must not interpret it as a causal increase in risk. Indicator displays should support professional interpretation rather than prescribe interventions. Connection with Part 2 should be evaluated as a workflow, not assumed from forecast accuracy.

## 5. Reproducing the analysis

### Repository and report figures

From the repository root, use Python and the packages in [requirements.txt](../requirements.txt). On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\build_part1_report_assets.py
```

The committed `eviction-pressure/results/` files are small summaries exported from the frozen local outputs for the methods presented here. The figure builder can redraw the comparison chart from these summaries without downloading data or fitting a model. The tradeoff illustration is a preserved export from the completed exposure audit. The county map has its own source and selection manifest; rebuild it with `scripts/build_part1_county_map.py` when the archived prediction, exposure and geometry inputs are available locally. The asset manifest records source paths, hashes and any filtering applied to the report summaries.

### Full analysis and remaining checks

Raw downloads, large generated outputs, caches, checkpoints and virtual environments are intentionally excluded from Git. **A fresh clone cannot reproduce the full experiment from the committed summaries alone.** The original source snapshots, preprocessing outputs, architecture registries and author-source archive must first be restored or reacquired with their recorded provenance. Live downloads may have changed. Acquisition and preparation steps are documented in [the data audit](../DATA_ACCESS_AUDIT.md), [county scope audit](../COUNTY_REPLICATION_SCOPE_AUDIT.md) and [architecture specification](../MARTIAN_ARCHITECTURE_SPECIFICATION.md); there is not yet a tested one-command fresh-clone rebuild.

The neural environment used Python 3.12.14, TensorFlow 2.22.0 and Keras 3.15.1. [requirements-martian-lock.txt](../requirements-martian-lock.txt) records exact packages. With the existing inputs and compatible x64 environment, these commands **verify saved results without retraining**:

```powershell
.\.venv-martian-x64\Scripts\python.exe scripts\verify_martian_step4.py
.\.venv\Scripts\python.exe scripts\verify_denominator_review.py
```

The pending checks are checkpointed and require substantial compute:

```powershell
.\.venv-martian-x64\Scripts\python.exe scripts\run_martian_step5.py status
# Start/resume only when another controller is not already running:
.\.venv-martian-x64\Scripts\python.exe scripts\finish_martian_step5.py
```

The controller runs one worker at a time to limit memory pressure, then summarizes and independently verifies only after every planned job finishes. Failed jobs retain completed checkpoints. Logs and results are local under `output/martian_step5_v1/`. Numeric source validation is a separate gate and may remain unresolved even after all model computations pass.

### Repository map

| Path | Contents |
|---|---|
| `eviction-pressure/REPORT.md` | This Part 1 report, parallel to the Part 2 report |
| `eviction-pressure/docs/` | Figures embedded in this report |
| `eviction-pressure/results/` | Small frozen metric summaries and checks for review |
| `scripts/martian_network.py` | Author-compatible network and training-only preprocessing |
| `scripts/evaluate_martian_step4.py` | Original matched-key evaluation |
| `scripts/run_martian_step5.py` | Frozen robustness protocol, paired checks and checkpointed fits |
| `scripts/verify_martian_step5.py` | Independent result verification |
| `martian_architecture_v1_spec.json` | Original architecture and evaluation choices |
| `martian_step5_v1_spec.json` | New check scope and locked hashes |
| `DENOMINATOR_ALERT_REVIEW_RESULTS.md` | Exposure, count/rate priority and abstention diagnostics |
| `PROJECT_ROADMAP.md`, `handover.md` | Current project plan and session state |

## Acknowledgements

We thank the teaching team of CPSC 1710, particularly Peter Yang for his analysis guidance.

Aggregate filing data come from the Eviction Lab Connecticut tracking data, with local CTData/Connecticut Fair Housing Center context. Census ACS/TIGER and BLS provide neighborhood, geography and labor inputs. The model follows Tabar and colleagues' IJCAI 2022 paper and available author implementation, with explicitly documented reconstruction choices. Codex assisted with source discovery, coding, checks and drafting; the project team directs the research questions and must review the interpretation. No tenant names, case-level addresses or individual risk scores were collected for this pilot.
