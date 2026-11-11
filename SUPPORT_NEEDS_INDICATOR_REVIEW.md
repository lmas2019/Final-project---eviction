# From filing pressure to useful support evidence

**Superseding update, November 10, 2026:** The user chose indicator reporting without automated intervention recommendations. See `INDICATOR_ACQUISITION_RESULTS.md` for newly acquired LCI, DSS, ACS and older HUD outputs. The acquisition-status table below is the earlier review, preserved for history; its unsecured-status statements for those sources are superseded. Response-suggestion proposals below are not current tool scope.

November 10, 2026. Decision review based on the acquired-data manifests, feature definitions, model results and public-source checks. No new model fitted, local distress feed acquired, provider contacted or tool deployed.

## Agreed product direction

Keep three separate views:

1. **Sustained pressure:** expected filing counts and rates, with observed history, for maintaining support where burden stays high.
2. **Emerging pressure:** expected increases relative to each tract's own available history, for investigating places that may otherwise be overlooked.
3. **Support evidence:** independently documented indicators that suggest which services to investigate. Allow **“specific support needs unclear.”**

Do not combine these into one automatic allocation score. Repeated appearance in a high-pressure list is not evidence that an area receives enough support. Geographic turnover alone is not success. Provider coverage/capacity is still unknown.

## Audit: what can we actually show?

“Forecast candidate” means worth evaluating, not demonstrated predictive importance. Current acquisitions are documented in `DATA_PULL_RESULTS.md`; feature universes/formulas are in `output/expanded_indicators/feature_definitions.json`. Existing input-delay assumptions are in `LIVE_UPDATE_ASSESSMENT.md`.

| Indicator family | Data held / geographic and timing limits | Forecast role | What support interpretation is defensible? | Pilot decision |
|---|---|---|---|---|
| Filing history, levels and changes | Monthly history for 32 selected tracts; assumed filing availability through t-2 at origin t. Revised snapshots, not historical release vintages. | Core baseline and forecast inputs; can compare sustained burden and increases. | Suggests planning for eviction-prevention/legal services. Does not identify arrears, case merits, completed evictions, homelessness or unmet demand. | **Show**, with dates, count/rate distinction and uncertainty. |
| Severe rent burden | Held: ACS 2017–2021 tract estimates, initially released Dec 2022; fixed in current experiments. | Structural candidate already included in selected regression group. Independent importance is not established. | Background affordability constraints; cannot say financial distress is newly rising. | **Context only**, label vintage and retain margins of error. |
| Household poverty/income | Held: same ACS vintage and tracts; all-household measures, not renter-only. | Structural candidates; avoid redundant measures. | Background economic constraints. Does not establish a new need for a specific program or individual eligibility. | **Context only**. |
| SNAP/public assistance receipt | Held ACS shares; slow, selected by eligibility and uptake. | Optional structural candidates; incremental value untested. | Describes benefit receipt, not unmet benefit need or service failure. | No emerging-needs alert. |
| Renter crowding, vehicle access, children and housing stock | Held ACS measures; universes differ. Children measure covers all households; building age covers all housing units. | Optional justified structural candidates. | Context for accessible outreach, transport or family-friendly delivery, subject to local review. Old housing does not prove current unsafe conditions. | Context only; no automatic demographic service assignment. |
| City unemployment/employment | Monthly city series held; unemployment uses t-3 under current assumptions. | Broad changing context; earlier experiments did not establish clear additional advantage from the dynamic feature group. | Citywide economic signal may support reviewing benefits/employment navigation. Cannot locate job losses within specific tracts. | Separate **city context**, not tract-specific explanation. |
| State unemployment claims | Weekly state series held, with missingness; current assumed 14-day buffer. Acquired town archives stop June 2022. | Regional shock candidate; not a current local feed. | State economic context only; cannot diagnose New Haven neighborhood needs. | Regional context, secondary priority. |
| City/metro asking rents | Monthly ZORI held through Sep 2026; city input uses t-2 assumption. ZIP series also held, but tract mapping unresolved. | Market-pressure candidate; city and metro not interchangeable. | Market context; does not observe sitting tenants' rent increases or arrears. | City context; **do not assign ZIP values to tracts**. |
| Rent/utility/legal-help requests | No usable historical 211 extract acquired. Provider advertises ZIP/region dashboards as recent as yesterday. Category availability, historical depth and release timing not audited. | High-priority candidate if a suitable historical feed is secured. Some legal/eviction requests may follow filing. | Category-specific help-seeking could support reviewing rent assistance, energy/benefits help or legal outreach at its actual geography. Requests are not unique households or population prevalence. | **Priority acquisition 1**. No present needs claims. |
| Pre-filing arrears/payment difficulty | No aggregate local feed held; would need a provider agreement or public release. | Close to nonpayment mechanism; potentially useful but untested locally. | Stronger evidence of payment-support needs in the covered population. A housing provider's tenants are not all tract renters. | **Priority acquisition 2**, aggregate only; no outreach sent. |
| Utility arrears/shutoff notices | No local historical panel held. Policy, billing cycles, seasonality and service territory matter. | Potential financial-stress signal; no local predictive evidence established. | Utility-assistance/benefits-navigation investigation, with eligibility/capacity checks. | Acquisition lead; do not infer from statewide energy costs alone. |
| Housing-code complaints/violations | Public LCI dashboard discovered; no validated tract-month extract held. Dashboard describes district-level open cases and monthly activity; event and publication history unresolved. | Potential lagged candidate after provenance, measurement and timing checks. | May indicate need for conditions advice, inspections and tenant advocacy. Complaints also reflect reporting access and enforcement activity. Open cases are a stock, not new monthly incidents. | **Priority acquisition 3**, preferably provider-published aggregates. |
| Assistance applications/pending cases | No compatible local historical feed held. | Potential need/access signal, but may occur after filing. | Applications, waiting time and disposition could inform assistance navigation and processing issues. More requests alone do not establish unmet need. | Partner-dependent lead; distinguish requests, awards and capacity. |
| Shelter/CAN demand and placements | No usable local aggregate time series held. | Separate downstream outcome/context; not a proxy label for eviction filings. | Directly relevant to shelter/housing navigation and rehousing planning within recorded coverage. | Separate pathway if acquired; never use later outcomes to explain an earlier forecast. |
| Service coverage/capacity | Directory exists; no verified capacity or service-use feed. | Not currently a model feature or gap measure. | Can identify possible referral organizations, not the most needed service, open slots or adequate coverage. | Directory links only; needs/capacity remain separate. |

## Interpretation policy for the tool

Every support-evidence item needs: indicator definition and universe; observation window; geographic unit; release/retrieval dates; comparison window; change magnitude; missingness and quality flags; source; limitations; and a separately labeled potential response.

Use three statuses:

- **Recent observed signal:** relevant dated local measurement with a valid comparison and adequate coverage. It is evidence of the measured phenomenon, not proof of cause or ranking of all needs.
- **Background context:** slow structural data, such as ACS burden. Never present it as a newly arising need.
- **Unavailable or insufficient:** no secured data, mismatched geography, unknown freshness, small/suppressed counts or an invalid comparison. Display the reason; do not substitute a confident service recommendation.

If evidence is ZIP-level, show a ZIP-level signal alongside the tract view with an explicit boundary mismatch. Do not manufacture tract precision through a simple ZIP assignment. A crosswalk can support estimates only with documented assumptions and uncertainty; it does not recover observed tract demand.

Assess change against comparable periods, including seasonality where history permits. Separate increased new requests from accumulated pending cases. Check coding, outreach, eligibility and reporting changes before interpreting a jump. Suppress unstable/small values according to source rules. Do not choose alert thresholds after looking for attractive evaluation results.

## Model explanations are a separate feature

For standardized linear/ridge models, a possible local explanation is coefficient times the difference between a feature and a declared reference, expressed in outcome units. Preserve the fitted scaler, coefficients, intercept and reference for each forecast origin. Explain the raw prediction separately from any nonnegative clipping. Contributions describe the fitted prediction; correlated inputs can share or shift apparent importance.

The current selected three-month regression uses history plus structural conditions. The existing forecasts therefore cannot honestly be explained as responses to current tract utility debt, rent arrears or repair needs. Validate any explanation implementation against reconstructed predictions before display. Group related inputs and keep slow structural contributions distinct from changes in recent signals.

Support suggestions must come from the independent evidence policy above, not from the largest model coefficient. A positive poverty coefficient does not establish that cash assistance is the best intervention. No causal intervention-effect claim is supported by this pilot.

## Next analysis: compare planning views without refitting first

Use saved forecasts on identical eligible tract/origin rows. Declare choices in a new experiment specification before calculating new rankings; all existing calendar outcomes have already been inspected, so this is exploratory.

1. Preserve both monthly and direct three-month horizons as different tasks; do not compare their raw errors as though outcomes were identical.
2. At each origin, compare expected case-count burden, expected rate intensity and increases relative to a **frozen, available historical reference**. For three-month outcomes, put the reference on the same three-month-total scale.
3. Compare forecast-based rankings against historical-level rankings and simple recent-change warning rules. A trailing-mean forecast can equal a chosen reference, so its change score may be zero everywhere; disclose ties and use a declared deterministic policy rather than calling tied choices informative alerts.
4. Examine fixed illustrative capacities (for example 3 and 5 tracts) and display both sustained-pressure and emerging-pressure lists with overlap. These are analysis settings, not partner-approved allocation limits. Also report when no forecast clears a meaningful-increase threshold rather than forcing alerts.
5. Report captured actual case burden, meaningful-event precision/recall, missed event onsets, warning timing, repeated flags and coverage across tract renter-population sizes. Count/rate event thresholds are sensitivity choices, not clinical or service standards. Existing illustrative two-case/two-per-1,000 monthly threshold can be retained as one labeled reference; do not apply it unchanged to three-month totals.
6. Analyze count and rate rankings side by side. Track neglected smaller tracts without making equal geographic rotation an optimization goal. Missing forecasts are not zero pressure. Report eligible-period coverage and denominator uncertainty.
7. Keep chronological training/validation rules for any later tuning. Already-inspected outcomes cannot become an untouched test merely by changing the metric. Future prospective collection is the strongest next check.

No bias correction is authorized by this update; preserve uncorrected forecasts.

## Acquisition plan and acceptance gates

| Priority | Desired minimum aggregate data | Accept only after checking | Useful provider/service connection |
|---|---|---|---|
| 1: 211 | Monthly request counts by category and available ZIP/region; preferably 3+ years; daily data only if consistent/usable | Category definitions and changes; request vs person unit; coverage; suppression; release timestamps; geography; pre/post-filing ambiguity; export/reuse terms | United Way of Connecticut; regional CAN. Requests for financial vs legal vs utility help could support different review pathways. |
| 2: pre-filing payment distress | Monthly covered renter households, arrears households/balances and new arrears, at permitted aggregate geography | Denominator; selection/coverage; notices before filing; repeated records; reporting lag; privacy/suppression; historical as-of availability | Voluntary housing/provider partner. Never ingest tenant names, addresses or household risk scores. |
| 3: LCI | Monthly new complaints/confirmed hazards and unresolved backlog, with event definitions and aggregate geography | Official provenance; export availability; district-to-tract compatibility; retrospective changes; deduplication; inspection vs complaint dates; enforcement-system breaks | LCI and tenant/legal partners for habitability navigation. Do not confuse fines or enforcement throughput with household need. |

Public checks today: [211 documentation](https://uwc.211ct.org/professionals/reports/) still advertises ZIP/region freshness, but this is not a secured export. [LCI dashboard](https://lci.city/data/housing-code) advertises daily refresh and describes digitization beginning September 2024 and enforcement changes in late 2024; current downloaded page text does not expose a usable historical numeric panel. The [official City LCI page](https://www.newhavenct.gov/government/departments-divisions/livable-city-initiative) was previously indexed but returned 403 on this recheck. Verify official linkage and export provenance before ingestion. No private/signed-in access attempted.

## What we can build now

A retrospective research view with filing history/forecasts, separate burden and increase rankings, dated structural context, broader economic context and provider-directory links. The support-evidence panel should currently say **“Specific emerging support needs cannot be determined from the secured data.”** That is a substantive finding of this review, not an empty field to fill with speculative recommendations.

Next implementation milestone: declare and run the saved-forecast ranking comparison above, while continuing public aggregate export checks for 211/LCI. Provider outreach requires explicit authorization and has not been sent.
