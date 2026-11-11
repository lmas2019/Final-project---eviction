# Public indicator acquisition: results and next uses

211 follow-up: `211_ACCESS_AND_INTERPRETATION.md` documents additional public routes checked and the request-versus-receipt distinction. No usable 211 series was secured. `211_AGGREGATE_DATA_REQUEST_DRAFT.md` is ready for review but has not been sent. Assistance receipt is not assumed to increase or decrease predicted pressure; it reflects both selection into assistance and potentially protective support.

November 10, 2026. **Five additional numeric data families acquired**, plus a public employer-notice inventory. These extend the previous data holdings; they have not been added to or validated in a forecasting model. No provider outreach, private data, authenticated sessions or individual tenant records were used.

## Product decision: indicators, not intervention recommendations

The user now wants professionals to interpret important indicators themselves. The tool should show:

- Observed indicator levels and changes, with dates, geography, units and quality limits.
- Background context, clearly separated from recent signals.
- Validated model contributions or incremental predictive value, if available, explicitly distinguished from observed changes and causal explanations.

**Remove automated support/intervention suggestions from the pilot scope.** The service directory remains a separate reference resource. Neither a large value nor a plausible relationship makes an indicator empirically important to our model. This decision supersedes the response-suggestion portions of `SUPPORT_NEEDS_INDICATOR_REVIEW.md` and earlier planning notes.

## What was acquired and prepared

| Source family | Acquired coverage | Prepared output in `output/acquired_leads/` | Appropriate use / remaining gate |
|---|---|---|---|
| **Housing-code activity** | 181 city-month metric observations across 7 series, September 2024–November 2026; 33 current district/status snapshot observations | `lci_city_monthly_activity.csv`; `lci_current_district_and_status_snapshot.csv` | Local activity context. Monthly series are citywide, not tract histories. November is partial. Districts must not be relabeled as tracts. Confirm independent official provenance and event definitions before model use. |
| **DSS monthly benefit enrollment** | 2,471 New Haven town/month/assistance-category records, January 2023–October 2026; 46 months and 64 TOAs | `dss_new_haven_monthly_all_toa.csv`; `dss_new_haven_financial_benefit_trends.csv` | Citywide changing context. Selected trends cover six cash/food categories individually: regular SNAP, transitional SNAP, TFA, SAGA, State Supplement and Refugee Cash Assistance. These are recipients, not households or applications. |
| **Additional ACS housing/access context** | Four additional 2017–2021 tables, 32 pilot tracts, 47 estimates plus corresponding MOEs | `acs2021_added_context_estimates_and_moes.csv`; `acs2021_added_context_features.csv`; definitions JSON | Five named structural measures: renters without phone service, older renter householders, renters lacking plumbing, renters lacking complete kitchens, and limited-English-speaking households. Background only; language is all-household, not renter-only. |
| **HUD CHAS affordability** | HUD's public ArcGIS release describes 2016–2020 ACS coverage; 881 Connecticut rows, with IDs matching all 32 pilot tracts; 412 source fields | `hud_chas2016_2020_id_overlap.csv`; `hud_chas_context_review_subset.csv`; dictionaries/labels JSON | Adds detailed income/burden and affordable-stock context. Fields include derived/related columns, not 412 independent predictors. Older geography and release timing need confirmation; not automatically joined to the model. |
| **HUD subsidized-housing snapshot** | December 2020 snapshot from HUD's public service; 745 Connecticut rows, 27 matching pilot IDs | `hud_subsidy2020_id_overlap.csv` | Older subsidy-stock context, not present service capacity or open units. Five pilot IDs have no matching record; missing records are not zero assistance. Boundary compatibility and snapshot definitions require checking. |
| **CTDOL WARN employer-notice index** | 104 public document entries across 2023–2026 | `warn_public_document_inventory.csv` | Acquired **inventory only**, not yet a layoff-count dataset. Public summary endpoint failed; worker counts and effective dates have not been extracted from documents. Employer location does not identify workers' home tracts. |

Raw source bytes, SHA-256 hashes, stable request URLs, retrieval times and failed attempts are retained in `data/lead_acquisition/`. Downloading a page or an API error is not counted as acquiring numeric data. The consolidated `acquisition_manifest.json` distinguishes parsed JSON, API errors, documentation and failed transport. `coverage_and_checks.json` records row counts and unresolved gates.

## Definitions and quality issues that matter

**DSS:** Provider metadata says counts below five are represented by zero. All 252 zero-coded observations in the full extract are flagged as suppressed-or-zero and masked in `usable_count`; original values are retained. Do not interpret them as observed zero recipients. A person may appear in multiple TOAs, so do not sum all categories to estimate unique recipients. Missing category-month rows remain missing. Prepared one- and twelve-month differences require the actual calendar comparison month, rather than the previous available row. Enrollment can fall because of policy, eligibility, renewal or access changes, not just reduced need. Recent months are revised for three months; no historical release-vintage panel was reconstructed. [State data and definitions](https://data.ct.gov/d/g7bd-zbqw).

**LCI:** Acquired measures include new cases, order letters, civil citations and four processing-time series. These describe recorded enforcement and workflow, not the prevalence of unsafe housing or unique distressed households. Absent months in a series remain absent; they are not filled with zero. November 2026 is incomplete. The dashboard describes digitization and enforcement changes in 2024. Current district/status counts are snapshots; no historical district panel was acquired. The source self-identifies as City LCI, but the official City page returned 403 during retrieval, so independent official linkage remains a gate. No case/address drilldown was requested. [Public dashboard](https://lci.city/data/housing-code).

**ACS:** All four tables match the same 32 pilot tract IDs. Census negative sentinel values were masked; estimates and MOEs were retained. Derived shares are within [0,1], with no missing named values. Derived-share MOEs are not yet calculated; small plumbing/kitchen estimates can have substantial uncertainty. These data do not establish current conditions. B25043 is telephone availability by tenure/householder age; the older-renter measure sums the age-65+ categories with and without phone service. [Official source directory](https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/data/5YRData/).

**CHAS:** The accessible official ArcGIS item describes 2016–2020, although the HUD main page advertises a newer 2018–2022 bulk product. They are different releases; do not label the acquired layer as the newest CHAS data. ID matching alone does not prove unchanged boundaries. Source values and labels are retained rather than treating every coded field as a cleaned predictor. Some dictionary labels appear inconsistent, so selected fields need definition checks before derived measures are adopted. [Official HUD item](https://www.arcgis.com/home/item.html?id=db5099395be44cbd8c6896136dbd5e7e); [CHAS product information](https://www.huduser.gov/portal/datasets/cp.html).

**Subsidy snapshot:** No matching records for pilot IDs 09009140101, 09009140102, 09009141301, 09009142605 and 09009361402. This may reflect geography, coverage or other source limitations and is not evidence that those tracts have no subsidized housing. The retained snapshot combines its own older Census context with subsidy records; do not silently mix its denominators with the pilot's renter exposure. [Official HUD service](https://services.arcgis.com/VTyQ9soqVukalItT/ArcGIS/rest/services/Snapshot_HUD_Picture_Subsidized_Households/FeatureServer).

## Leads still unresolved

| Lead | What was tried | Current barrier / next useful action |
|---|---|---|
| 211 rent, utility and legal-help requests | Public dashboard and DataHaven published analysis inspected; provider documentation confirms geographic needs dashboard | Dashboard returns 403. Inspected analysis has images and methods, not a historical numeric export. Need an authorized public export or aggregate data agreement; no access-control bypass attempted and no request sent. |
| Newest CHAS and 2024/2025 HUD subsidy files | Advertised HUD bulk links, alternate public host and direct file requests | Empty responses. Older official ArcGIS aggregates were acquired as a clearly dated fallback, not represented as equivalent replacements. |
| Direct rent arrears, payment plans and pre-filing notices | Reviewed existing public leads | No usable public local historical aggregate feed found. Provider agreement likely needed. |
| Utility arrears/disconnections | State open-data catalog and public agency/source search | Program descriptions found; no compatible local historic numeric panel secured. Utility assistance programs are not datasets of arrears. |
| Current town unemployment claims | Catalog recheck against existing acquisitions | Existing town archives still stop in 2022; recent state claims/city employment remain broader alternatives. No new current town claims feed secured. |
| Assistance applications, shelter/CAN demand and capacity | Existing leads reviewed | No compatible local history acquired. Directory entries are not measures of staffing, slots, receipt or unmet demand. |
| WARN quantitative fields | Public document indexes acquired; specialized summary endpoint queried | Server returned 500. Index is usable for discovery, but counts/dates require further extraction and verification. |

## Checks completed and reproducibility

- Successful downloaded files hash-checked against provenance; JSON parsed and API error objects identified separately.
- DSS downloaded row count reconciled to a separate server count query; unique town/month/TOA keys checked. Exact TOA selection avoids accidentally including medical categories whose names mention cash assistance.
- All LCI label/value/sample-size arrays checked for alignment; unique metric-month keys and nonnegative values checked. Partial month flagged.
- ACS 32-tract membership, duplicate IDs, sentinel handling and derived share ranges checked against saved table shells.
- CHAS downloaded row count reconciled to server count (881); duplicate IDs and transfer-limit flags checked. Subsidy response also checked for duplicate IDs and truncation flags.
- All four WARN annual indexes fit a single returned page; names/modified dates retained. Notice count is not worker count or necessarily a count of unique layoff events.

Run `.venv/Scripts/python.exe scripts/acquire_indicator_leads.py <request-file>` for a specific request manifest, then `.venv/Scripts/python.exe scripts/prepare_acquired_leads.py`. Request manifests are saved under `data/lead_acquisition/requests/`. Network access is needed only for acquisition. Originals remain separate from prepared outputs. Source reuse terms still need review before redistribution.

## Next modeling step

Use city benefits and city housing-code activity as **separate candidate feature-group experiments**, after their actual availability and measurement gates are resolved. They cannot explain tract differences by themselves. Compare added predictive value on chronological validation, rather than selecting variables by attractive correlations on the inspected evaluation period. Keep CHAS/subsidy/ACS context separately versioned until geographic and release-date compatibility is established.

For display, distinguish **“indicator changed”**, **“indicator contributed to this prediction”**, and **“indicator improved validation performance.”** They are different claims. Do not rank new acquisitions as the most important drivers before testing, and do not recommend interventions from them.
