# Data access and pilot feasibility

Checked November 10, 2026. Public, unauthenticated sources only. No personal accounts or partner systems accessed; no messages sent.

Later acquisition update: `DATA_PULL_RESULTS.md` supersedes candidate-access statuses for additional ACS tables, Zillow, BLS counts and claims. Historical town claims were obtained but end in June 2022; recent statewide claims are available. 211 and operational pre-filing feeds remain unsecured.

## Decision

**We can assemble the essential public inputs for a retrospective tract-level forecasting pilot. We cannot yet claim that all inputs for a live, actionable early-warning service are available.**

The successful downloads and join checks establish access, not predictive value, reporting completeness, or an ability to prevent eviction. The first build should test whether area conditions and lagged economic signals improve forecasts over filing history alone. Household-level rent arrears, pre-filing notices, recent service demand, and provider capacity are not secured.

## What is actually available

| Input | Verified access and saved content | Timing and role | Readiness |
|---|---|---|---|
| Eviction filings | Eviction Lab Connecticut monthly aggregate CSV; 32 selected city tracts match, with 2,592 tract-month observations for Jan 2020-Sep 2026 | Monthly outcome and lagged filing-history inputs; downloaded snapshot updated Oct 10, 2026 | Accessible; reporting completeness and delay unresolved |
| Map geography | Official 2020 Census tract and incorporated-place cartographic boundaries | 32 tracts selected by near-complete containment in New Haven city, place 0952000 | Join check passed for this vintage |
| Renter households | Official ACS 2017-2021 B25003 estimates and margins of error | Denominator/background; five-year estimate, released Dec 8, 2022 | All 32 have positive estimates; uncertainty flags needed |
| Rent burden | Official ACS 2017-2021 B25070, including margins of error | Structural housing condition, not a monthly stress signal | All 32 have usable component estimates |
| Median household income | Official ACS 2017-2021 B19013, including margins of error | Structural condition; dollars are 2021 inflation-adjusted | All 32 have usable estimates |
| Employment conditions | Official ACS 2017-2021 B23025, including margins of error | Area background, not current local unemployment | All 32 have usable estimates |
| Monthly unemployment | BLS LAUCT095200000000003, verified against official area/series metadata as New Haven city/town unadjusted unemployment rate | Jan 2017-Sep 2026 returned; dynamic citywide context shared across tracts | Accessible; Oct 2025 missing, historical release timing unverified |
| New Haven town filing totals | Existing CTData daily aggregate extract | Comparison with tract totals; same underlying data-provider lineage | Accessible; discrepancies unresolved |
| Rent arrears and pre-filing distress | No suitable tract-month feed obtained | Would help detect emerging crises earlier | Not secured; not an input to the current feasible design |
| Legal-support demand, capacity, or receipt | No compatible operational dataset obtained | Needed to assess service gaps or inform actual triage | Not secured; exploratory partner-dependent extension |

Poverty and rent levels were brainstorming possibilities, not required fields in this minimum specification. They have not been downloaded in this audit. Extra predictors should be justified before adding more tables.

## Sources and reproducibility

- [Eviction Lab download page](https://dev.evictionlab.org/eviction-tracking/get-the-data/) links to the [Connecticut monthly file](https://dev.evictionlab.org/uploads/connecticut_monthly_2020_2021.csv) and [data dictionary](https://eviction-lab-data-downloads.s3.amazonaws.com/ets/data_dictionary_weekly_monthly.xlsx). Despite its filename, the CSV contains later years. A separate refresh on November 10 still reported Oct 10, 2026 as its last update and included partial October data. Do not infer freshness from the request date.
- [Official ACS 2021 bulk tables](https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/data/5YRData/) provide B25003, B25070, B19013, and B23025 without an API key. National originals are retained under `data/access_audit/`; Connecticut derivatives are under `output/data_access_audit/`. [Table shells and geography labels](https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/documentation/) were also saved and checked.
- [ACS release documentation](https://www.census.gov/programs-surveys/acs/news/data-releases/2021/release.html) establishes that 2017-2021 estimates became public December 8, 2022. They are not valid as-as-known forecasting inputs before that date.
- [Official 2020 cartographic files](https://www2.census.gov/geo/tiger/GENZ2020/shp/) supplied Connecticut tracts and places. These are generalized 1:500,000 boundaries, not parcel-level geography. Saved derivative geometry retains native NAD83 coordinates and an explicit EPSG:4269 declaration; reproject for strict WGS84 web-map workflows.
- [BLS public API](https://api.bls.gov/publicAPI/v2/timeseries/data/LAUCT095200000000003?startyear=2017&endyear=2026) supplied monthly observations without a key. [Official series metadata mirror](https://downloadt.bls.gov/pub/time.series/la/la.series) and [area metadata](https://downloadt.bls.gov/pub/time.series/la/la.area) identify the series. The metadata mirror's end period is older than the API's observations; use metadata for identity, not current completeness. The API disabled catalog metadata in this request.
- [CTData's report](https://www.ctdata.org/evictions-report-2024) supplies local methodology/context. Its [map configuration](https://evictionmap.ctdata.org/js/config.js) reported a November 4, 2026 publication date when checked. That does not establish the latest complete filing month, nor refresh our saved October snapshot automatically.

`scripts/audit_data_access.py` downloads or reuses sources and records URLs, timestamps, byte counts, and SHA-256 hashes. `scripts/build_access_audit.py` performs geographic and tabular checks without training a model. Run them with the project virtual environment; fetching needs public network access. The second script is local and reproducible from saved inputs. Exact dependencies, including pyshp, are in `requirements.txt`.

## Compatibility and quality checks

1. **Geography:** all 32 selected tracts are >99% contained in the New Haven city boundary using a screening intersection in native longitude/latitude. No materially partial tract passed the selection threshold. Every selected tract ID matches both the filing source and ACS tables. This is a match for the selected 2020-boundary/2021-ACS combination, not a blanket match to every vintage. Connecticut changed county-equivalent coding beginning with 2022 ACS products; newer tables require an explicit crosswalk. See [Census geography-change documentation](https://www.census.gov/programs-surveys/acs/technical-documentation/table-and-geography-changes/2022/geography-changes.html).
2. **Panel:** no duplicate filing GEOID-month keys. Each of 81 retained months has all 32 tracts. There are 680 explicitly recorded zero-filing cells; missing rows were not imputed as zero. October 2026 is excluded as partial. A rectangular panel alone does not prove complete court reporting.
3. **ACS:** no missing or zero renter denominators among selected tracts; estimated renters sum to 36,187. Three tracts have renter-estimate margins of error above 30% of their estimate. Negative ACS sentinel values are treated as missing. Component margins of error are retained; derived ratio uncertainty has not been calculated. Rates will require uncertainty flags or sensitivity analysis.
4. **Reconciliation:** selected tract totals are 9,098 filings versus 9,589 in the saved town extract over the same 81 months: 491 fewer (about 5.1%). Only six months agree exactly. All differences in this comparison are deficits in tract totals. Missing geographic assignment is a plausible explanation, not established by this check; revisions, scope, and source-processing differences also need investigation. Do not distribute the missing cases across tracts or interpret low mapped counts as low need. Both products share CT Fair Housing Center lineage, so this is not independent validation.
5. **Monthly economic data:** the BLS series contains a missing value for October 2025. Preserve it as missing; do not substitute zero unemployment. It is citywide and will not differentiate tracts on its own. As an earlier predictor, it must be lagged according to its publication date, not simply its observation month.

## What this means for the early-warning idea

The accessible inputs support forecasts combining **persistent area vulnerability**, **past filing patterns**, and potentially **lagged citywide economic conditions**. That can be tested as an early-warning hypothesis. It does not yet supply direct monthly measures of tract-level arrears, job losses, notices to quit, or unmet support demand.

CTData's report notes that notices to quit are not captured in its filing analysis. A case-filing dataset cannot reconstruct a complete stream of those earlier notices. No public, compatible notices/arrears feed was secured during this audit; that is an access gap, not proof that none exists.

Using a frozen 2021 denominator in later months yields filings per 1,000 **estimated 2021 renter households**, not a measured current-month household risk. For a first retrospective feature comparison, begin forecast dates after the ACS release and label the fixed vintage. For an operational map, prefer more recent compatible vintages and a release-date-aware history. Access to newer ACS bulk directories was confirmed, but newer data and county-code crosswalks have not been downloaded or joined.

## Access failures and unresolved gates

- Census API returned HTML instead of JSON; Census Reporter and DataUSA endpoints returned HTTP 403. Official Census bulk downloads worked, so these failures do not block the minimum pilot.
- The main Eviction Lab domain and one BLS download host returned 403; public source-linked development downloads and BLS's public metadata mirror worked. No signed-in sessions or authentication data were used.
- Public aggregate Eviction Lab downloads explicitly invite reuse with citation. A specific redistribution license was not established here; retain attribution and review terms before publishing a data bundle. Do not assume a software repository's license covers data.
- Exact filing reporting latency, historical revisions/as-of releases, city/tract reconciliation, current-vintage denominators, and operational service capacity remain open. No operational lead-time guarantee is justified.

## Next build, after reviewing these findings

1. Use the selected 32 tracts and frozen source snapshots to assemble a release-aware research panel. Keep discrepancy and denominator-uncertainty flags visible.
2. Test filing-history-only regression against a separately declared model adding ACS context; optionally add verified, appropriately lagged BLS data. Compare all models with moving-average and seasonal baselines.
3. Resolve reconciliation and latency before interpreting geographic rankings for outreach. Preserve the already-inspected city test results; define panel evaluation dates explicitly before fitting.
4. If direct early distress signals are central to the intended service, prepare a request for aggregate monthly arrears, help-seeking, or service-demand data from a willing partner. No request has been sent. Ask about geography, time coverage, publication lag, missingness, definitions, permitted use, and available capacity.

**Readiness:** public-data research pilot: feasible with documented limitations. Live support-triage map: not yet established.
