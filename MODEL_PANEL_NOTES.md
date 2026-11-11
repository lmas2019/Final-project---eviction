# Candidate modeling panel: geography and timing

Built November 10, 2026. This step aligns candidate inputs; it does not fit a new model or generate a risk map.

## What is ready

`output/model_panel/candidate_tract_month_panel.csv` contains **1,440 rows: 32 New Haven tracts x 45 target months, January 2023-September 2026**. Target and history are Eviction Lab geocoded tract filing cases. Rates are cases per 1,000 estimated 2017-2021 renter households, not individual probabilities or current-month household counts.

Every tract joins to the same 2020-geography ACS context. All target months occur after the ACS estimates' December 8, 2022 public release. Original data snapshots and previous city-model results remain unchanged.

## Timing policy

The forecast is issued at the start of the target month. Each feature uses earlier observation periods. Monthly lag offsets are measured from the observation month's first day, as encoded in `panel_spec.json`:

| Input | Rule used in this research panel | Status |
|---|---|---|
| ACS 2017-2021 | Usable on/after December 8, 2022; frozen vintage | Documented initial release; subsequent historical revisions not reconstructed |
| Filing history | Latest observation is target month minus 2 | Assumed availability schedule; reporting completeness not established |
| City unemployment | Observation is target month minus 3 | Assumed schedule, not a verified release-by-release calendar |
| City rent index | Observation is target month minus 2 | Assumed schedule; current smoothed/revised history |
| State weekly claims | Four most recent weekly observations with week date +14 days <= forecast origin | Assumed release buffer; all four values must be present |
| Target label | Assumed available at first day of target month +2 | Must be respected when constructing training windows |

For example, a forecast issued March 1, 2025 uses filing and rent observations no later than January 2025, unemployment no later than December 2024, and weekly claims no later than February 15 under the 14-day rule. The entire February calendar month cannot be assumed known on March 1.

`monthly_input_timing.csv` shows observation periods and assumed availability dates for every forecast origin. **These rules prevent using future observation periods under the chosen assumptions; they do not establish historical real-time availability.** Current snapshots can contain revisions or smoothing based on later information. Passing timing checks is not proof of a leakage-free as-of backtest.

[BLS LAUS](https://www.bls.gov/lau/home.htm) documents local labor estimates and revisions; [Zillow methodology](https://www.zillow.com/research/methodology-zori-repeat-rent/) explains its asking-rent index. Exact local release calendars and historical vintages are not reconstructed here. Before operational use, replace assumed dates with actual source publication information and store future snapshots. A longer-lag sensitivity experiment should be declared before model results are inspected.

## Geographic decisions

- Use the 32 selected 2020 New Haven tract IDs for targets, historical rates, and ACS context.
- City labor and city rent are shared monthly context repeated across tracts. They do not measure separate tract-level shocks. State claims are explicitly state-level context.
- Exclude ZIP rents until a verified crosswalk and sensible allocation rule exist. Exclude metro rent from the first comparison because city rent is available and the geographies differ.
- Exclude town claims from this period: their archives end in June 2022.
- Keep uncertainty flags for the three tracts whose renter-estimate MOE exceeds 30% of the estimate. Derived rate/ratio uncertainty still needs assessment.

## Filing reconciliation investigation

The same CTData October 6 aggregate snapshot was obtained and its city totals reproduce the saved city extract. The file has old tract IDs, including 140100/141300/142603 where the selected 2020 geography uses changed IDs. The [official 2010-2020 Census relationship file](https://www2.census.gov/geo/docs/maps-data/data/rel2020/tract/tab20_tract20_tract10_st09.txt) identifies 31 older tracts whose land maps into the selected 32 current tracts.

Over the same 81 months (Jan 2020-Sep 2026), the totals are:

| Product | Cases |
|---|---:|
| CTData town totals | 9,589 |
| Eviction Lab selected 2020 tract totals | 9,098 |
| CTData selected older tract totals | 8,301 |

Boundary-vintage differences are therefore real, but switching tract IDs does **not** reconcile the products. An identifier union also leaves the old CTData total unchanged. Missing geography, different geocoding, processing, and revisions remain possible contributors; aggregate files do not establish how much each contributes. Neither missing cases nor old-tract cases are allocated to new tracts.

The target is consequently **recorded geocoded filing pressure**, subject to coverage limitations. A low predicted value must not be taken as proof of low actual need. This prevents operational ranking claims, but allows an explicitly limited source-consistent research experiment.

`filing_product_reconciliation.csv` and `reconciliation_summary.json` record the comparison. `outcome_quality_diagnostics_NOT_predictors.csv` stores same-month coverage deficits separately; these are outcome-derived diagnostics and must never enter predictors. Early exploratory files under `data/alignment/` using a simplified polygon containment screen were rejected; only the official relationship-file comparison is reported.

## Candidate comparison groups

| Group | Inputs | Eligible rows |
|---|---|---:|
| History | Latest available rate, trailing mean, prior-year month, seasonal sine/cosine | 1,440 |
| History + structure | Above plus severe rent burden, household poverty, renter share in 5+ unit buildings | 1,440 |
| History + structure + dynamics | Above plus lagged city unemployment, three-month unemployment change, twelve-month city rent growth | 1,376 |
| Above + statewide claims | Above plus four-week means of initial and continued claims | 1,376 |

October 2025 unemployment is missing. Under the declared lag it affects January 2026's level and April 2026's three-month change, excluding 64 rows in the expanded comparisons. No forward filling or zero substitution was applied. Compare all methods on the **same 1,376 eligible rows** when assessing incremental feature value; larger history-only coverage can be reported separately.

Additional ACS and time-series candidates remain in the panel for declared later experiments. More columns are not permission to run unrestricted feature searches. The primary feature groups are recorded explicitly in `panel_manifest.json`; target columns, dates, GEOID and outcome diagnostics are prohibited as numeric predictors.

## Validation before fitting

`scripts/verify_model_panel.py` independently checks keys, shared geographic scope, availability dates under assumptions, feature exclusions, a fixed January 2023 lag calculation against source counts, and propagation of missing unemployment. All checks passed. The panel builder also checks positive denominators, complete target coverage and weekly spacing.

Next declare chronological training/validation windows before fitting. At each fitting date, restrict training to rows with `label_assumed_available_at <= fit_date`; holding out future predictors alone is not enough. Choose any scaling/imputation on training data only. Use common months for feature-group comparisons and sensitivity analysis excluding uncertain-denominator tracts. Repeated monthly rows do not turn 32 fixed ACS contexts into independent new geographic observations.

The earlier city test includes 2025-2026 and has already been inspected. Do not label a panel experiment over those same calendar outcomes as an untouched independent confirmatory test. Use transparent retrospective/exploratory wording, lock the comparison specification, and reserve genuinely new releases for a prospective evaluation.

## Reproduce locally

```powershell
.venv/Scripts/python.exe scripts/check_filing_geography.py
.venv/Scripts/python.exe scripts/build_model_panel.py
.venv/Scripts/python.exe scripts/verify_model_panel.py
```

Geography diagnostics require the saved public CTData aggregate and official Census relationship file under `data/alignment/`. The main panel uses the already-prepared downloads. No network calls or model fitting occur in these three commands. Input hashes, chosen feature lists, timing policy and exclusions are saved in `panel_manifest.json`.
