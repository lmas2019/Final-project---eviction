# 211 access follow-up and interpretation

**Further pursuit update:** `211_ACCESS_PURSUIT_UPDATE.md` records newly acquired published 2025 regional/district summary figures and a 2026 CTData workbook lead requiring publisher assistance. There is still no usable monthly 211 time series. The new structured snapshot is `output/acquired_leads/211_published_2025_summaries.json`; it is not model-ready history.

November 10, 2026. **No usable Connecticut/New Haven 211 numeric time series acquired in this follow-up.** Public alternatives were investigated; the most concrete next route is a provider-supplied aggregate export. A ready-to-review request is in `211_AGGREGATE_DATA_REQUEST_DRAFT.md`. It has not been sent or submitted.

## Access findings

| Route | Actual check | Finding |
|---|---|---|
| Connecticut 211 Counts | Repeated direct public request; United Way official links confirmed | HTTP 403 persists. This does not prove the site is unavailable to everyone or that provider access is restricted; it is the result in this environment. No login, challenge bypass or private endpoint probing attempted. |
| CTData ACE/211 page | Inspected published page, linked workbook, category definitions and public aggregate Tableau CSV route | Page describes a subset involving children/families, covering 2018–June 2023 in its text. CSV route returned 404; retrieved Tableau HTML contained an empty configuration, not data. Do not claim the dashboard itself is universally broken based on this result. |
| CTData “Download the Data” | Download succeeded; workbook sheet names inspected | File is the 2021 YRBS ACE/PCE survey workbook, **not a 211 call export**. Not imported as a 211 dataset. |
| 211 Data Pulse | Official FAQ and listed state coverage inspected | Connecticut is absent from the published coverage list, and the FAQ explicitly says downloads are not offered. No attempt to extract undisclosed data behind that restriction. |
| Connecticut open-data catalog | Public catalog query for 211 | Returned Birth to Three datasets, not an appropriate 211 service-request history. Search result is not a numeric acquisition. |
| United Way “Data Glance” archive | Official archive inspected | Describes newly added service listings, not a monthly demand dataset; not a substitute for call counts. |
| DataHaven published analysis | Reviewed earlier acquired article and its methods | Demonstrates that an aggregate-data collaboration is possible. Inspected page provides figures/methods, not the required downloadable monthly panel. |
| CT HMIS aggregate request | Public request form inspected | Explicitly offers de-identified aggregate tables and geographic options including Greater New Haven/city. A useful **separate housing-system pathway**, not proof it can supply all 211 rent/utility/legal request categories. |

Source downloads and failed-attempt provenance are in `data/lead_acquisition/`; request manifests are `requests/211_followup_round1.json` through `round3.json`. The supplemental follow-up manifest is `output/acquired_leads/211_followup_manifest.json`. Documentation downloaded successfully is not counted as acquired numerical observations.

## What the variable actually measures

Keep these distinct wherever the source allows:

| Measurement | Meaning | Does not establish |
|---|---|---|
| Expressed need / assistance request | A recorded attempt to find help for a stated problem | Assistance received; all local need; unique households; a pre-filing event |
| Referral | Information or connection to a possible provider | Eligibility confirmed, appointment attended, payment or successful resolution |
| Application / pending application | An attempt to enter a program, possibly waiting | Award, delivery or effectiveness |
| Award / actual receipt | Support approved or delivered, with dates/amounts if recorded | What would have happened without support |
| Recorded referral gap / unmet need | Source-defined failure to identify an acceptable resource | All unresolved need; a referral can be made and still not result in help |
| Verified outcome / resolution | Whatever a follow-up actually measured | Causal effect or full resolution unless defined and observed |

The national Data Pulse definitions make the request/referral distinction explicit, but its rules must not be assumed to be Connecticut's counting rules. CT definitions, deduplication, follow-up and channels need provider confirmation. The United Way CT page titled “How 211 Collects Data” primarily describes maintenance of the **provider resource directory**, not a full methodology for client request counts.

## The user's chicken-and-egg concern is correct

Financial distress can increase both help-seeking and later filings. Assistance is often targeted to people already struggling; receiving it may then reduce their subsequent filing risk. Awareness, eligibility, language/access, outreach and available funding also affect who asks for and obtains help. Filing itself can trigger a request for legal or financial assistance.

Consequently, assisted people can have higher observed filing rates than other people **even when assistance helps them**. Hypothetical illustration: recipients would have faced 20% risk without aid, aid reduces it to 10%, while a less distressed comparison group faces 2%. The assisted group still has a higher observed rate. These numbers illustrate selection; they are not project results and cannot be estimated from our current aggregates.

Likewise, an area with few recorded requests may have low distress, poor awareness/access, low trust or missing data. More requests after an outreach campaign can represent better access rather than worsening conditions. A drop in requests after a program closes is not necessarily improvement.

We should therefore say **“recorded rent-help requests increased”**, not “assistance made this area more at risk” or “the underlying untreated risk increased by X.” A positive predictive coefficient does not establish harm; a negative coefficient does not establish effectiveness. Controlling for other observed variables or adding a lag does not by itself solve this causal problem.

## What our forecast can and cannot estimate

The current task predicts **recorded future filings under the service and policy conditions represented in the data**. It does not estimate untreated housing need or the number of filings that assistance prevented. If assistance successfully prevents filings, those avoided filings will not appear in our outcome; low filing counts are not proof of low underlying distress.

This supports keeping a separate indicator view alongside the filing forecast. Professionals can see rising help-seeking even if predicted filings stay flat. Do not subtract request counts from filings, treat requests as additional filings, or combine them into a claimed measure of unmet need. These are area-level signals, not statements that the same households appear in both sources.

If the tool later changes outreach/service delivery, those changes can alter both requests and filings. Record the changes and monitor forecast performance rather than assuming the old relationships remain stable.

## Modeling and display decisions

1. Start with categories measuring **expressed rent/utility needs**, subject to their definitions. Keep legal/eviction and shelter categories separately labeled because they may be downstream of a filing or housing loss. Do not assume all 211 contacts are leading indicators.
2. Use only observations released by the forecast origin. A request after the target filing cannot be used to predict that filing. Even requests before the forecast origin can concern earlier filings; where aggregate data cannot separate this, document the ambiguity. A lag limits look-ahead but does not identify causality or prove pre-filing status.
3. Compare history-only, history plus help-seeking, and history plus any available service-process/receipt variables as separate feature groups. Choose specifications on chronological validation. Do not build a rule that treats assistance receipt as automatically increasing or decreasing pressure.
4. Measure incremental prediction of emerging increases and sustained burden, not just contemporaneous correlations or MAE. Compare within-area changes and check outreach/coding/program changes; correlations between raw counts can mainly reflect population size.
5. Preserve the actual geography. ZIP-level requests are a ZIP-level overlay, not observed tract counts. Use town counts as city context if that is all that is available. No individual linkage requested.
6. Show dates, units, request counts, trends and uncertainty as observed indicators. Show model contributions separately, with conditional rather than causal language. A recorded no-referral gap is not the complement of a successful-assistance count.
7. Future assistance-effect evaluation would require a separate design, appropriate data and assumptions, potentially randomized assignment or a credible natural experiment. It is outside this pilot's forecast evaluation.

## Research context

Washington University's original St. Louis analysis found contemporaneous associations between rent-help requests and filings. It supports investigating the signal, but does not validate advance prediction in New Haven or show that assistance increases eviction risk. [Original analysis](https://hcrl.wustl.edu/preventing-eviction-the-st-louis-case-for-starting-with-211/).

Research exploiting variation in assistance-processing delays in Franklin County suggests timing can affect later filings; it is not a local estimate for New Haven. [Original study](https://www.sciencedirect.com/science/article/pii/S0094119026000628). A separate lottery-based study of pandemic rental assistance finds improved payment outcomes with limited evidence of effects on extreme housing instability in that setting. These findings caution against assuming a fixed protective effect across programs, periods and outcomes. [Research paper](https://www.nber.org/system/files/working_papers/w32463/revisions/w32463.rev1.pdf).

## Primary source links

- [United Way Connecticut dashboard documentation](https://uwc.211ct.org/professionals/reports/)
- [Connecticut 211 Counts flyer](https://uwc.211ct.org/wp-content/uploads/2015/01/211counts.pdf)
- [CTData 211 subset and time coverage](https://www.ctdata.org/ace-data-211)
- [CTData category definitions](https://www.ctdata.org/211-descriptions)
- [211 Data Pulse definitions, coverage and download policy](https://211datapulse.org/faqs.html)
- [United Way of Connecticut public contact route](https://www.ctunitedway.org/contact-us/)
- [CT HMIS aggregate-data request form](https://cthmis.com/hmis-data-access-insights/cthmis-data-request-form/)
- [DataHaven 211 analysis and counting methods](https://ctdatahaven.org/datahaven-analysis-connecticut-211-calls-reveals-widespread-increase-requests-food-and-housing/)
