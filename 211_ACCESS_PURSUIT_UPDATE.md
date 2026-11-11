# 211 pursuit: new published figures and the remaining access route

November 10, 2026. **New result: published numeric 211 snapshots acquired. The monthly New Haven/ZIP history remains unavailable.** This updates the earlier statement that no numeric 211 outputs had been acquired; it does not claim the historical-feed problem is solved.

## What we obtained

United Way of Greater New Haven publishes one-page ALICE advocacy sheets containing 2025 211 service-request totals and category shares. Downloaded the regional sheet and Senate districts 10/11 sheets, extracted text and visually checked the entire pages. Saved 18 directly published measurements in `output/acquired_leads/211_published_2025_summaries.json`, with individual source URLs, units, report geography and uncertainty flags. Raw PDFs/provenance are in `data/lead_acquisition/`.

| Geography as labeled by report | Reported total requests, call + web | Housing/shelter share | Observation label |
|---|---:|---:|---|
| UWGNH 12-town service area | 51,247 | 38.9% | 2025 |
| Connecticut Senate district 10 | 38,200 | 43.3% | 2025 |
| Connecticut Senate district 11 | 37,634 | 43.5% | 2025 |

The extract also contains the four other reported category shares: mental health/addictions, food, employment/income and healthcare. **No exact category counts were derived from rounded percentages.** These reports are for context and access discovery, not model training. [Public source page](https://www.uwgnh.org/alice-district).

### Important limits

- The reports label the figures “2025”; precise start/end dates and data extraction dates are not stated on the checked pages.
- Report geography is not the City of New Haven or a census tract. District boundaries and call-location attribution must be confirmed.
- District 10 and 11 totals together exceed the regional total. That does not prove an error: ZIP allocation, geographic overlap or different extraction definitions/windows may explain it. **Do not add or reconcile these as a disjoint partition** until the source explains their construction.
- Requests include call and web activity. They are not unique residents or households, actual assistance receipt, or pre-filing counts.
- A single annual snapshot cannot show an emerging monthly increase or validate advance prediction.

## Other new routes checked

**2026 CTData/OEC Local Needs Assessment workbook:** CTData's current [Children & Families page](https://www.ctdata.org/children) advertises a May 2026 spreadsheet including 211 call measures. Its public link redirects to Microsoft sign-in in this environment. Stopped there: no account, session, cookies or login used. This is a specific potentially useful export to request from CTData, not an acquired dataset. Ask whether they can share the public aggregate workbook or its 211 tab separately, including category, population and period definitions.

**Historical housing profiles:** Followed the [official housing-profile site](https://housingprofiles.pschousing.org/), its public map and linked profile application. Downloaded 2020/2022 New Haven PDF profiles. Text inspection found no 211 section or measures; no numeric 211 observations extracted from them. The currently served profile application assets also did not reveal a 211 data export. A public repository link returned 404. These are recorded dead ends, not new 211 data.

**Previously exhausted routes:** The Counts dashboard returned 403 in the prior checks; the public CTData aggregate CSV route returned 404; Data Pulse lists no CT coverage and does not offer downloads. This pass prioritized new publisher sources rather than repeating identical blocked requests. No access-control bypass was attempted.

## Best contacts and minimal asks

No contact has been made. These are verified public routes, not commitments that a provider will supply data.

| Priority | Route | Concrete ask |
|---|---|---|
| 1 | **United Way of Greater New Haven**, public office **203-772-2010**, [ALICE report page/contact link](https://www.uwgnh.org/alice-district) | Ask which staff prepared the 2025 district sheets, whether their underlying 211 extract can be shared, and how district versus regional geography/timing was defined. Request monthly New Haven rent, utility and housing/shelter counts if available. They may need to refer us to United Way CT, the source operator. |
| 2 | **United Way of Connecticut**, public office **860-571-7500**, [contact form](https://www.ctunitedway.org/contact-us/) | Request the supported export or aggregate research-data process, referencing the public UWGNH sheets and dashboard 403. Existing full draft remains in `211_AGGREGATE_DATA_REQUEST_DRAFT.md`. |
| 3 | **CTData Collaborative**, **info@ctdata.org**, [State-published special-data-request route](https://business.ct.gov/knowledge-base/articles/special-data-requests) | Request the public 2026 OEC needs-assessment workbook/211 tab and documentation, or an alternative accessible aggregate export. Do not assume it contains all callers or monthly history. |
| 4 | **DataHaven**, [public contact route](https://ctdatahaven.org/contact/) | Ask whether an existing shareable aggregate table behind its published 2023/2024 211 analysis exists, or who at United Way CT manages requests. Keep scope small; its [assistance policy](https://ctdatahaven.org/about/) notes limits on support for independent projects. |

### Short first message, ready for user review

Subject: Underlying 211 aggregates for your 2025 New Haven-area district reports

Hello,

I am working on a Yale Introduction to AI Applications student research pilot on area-level eviction-filing pressure in New Haven. I found your 2025 ALICE district sheets reporting 211 service requests. Could you point me to the person who prepared those figures or the process for obtaining their underlying aggregate data?

Our first priority is monthly rent/utility/housing-help request counts for New Haven or available ZIP reporting areas, preferably 2023 through the latest complete month. A small existing export would be useful; we do not need individual records or identifying information. We would welcome your normal suppression rules and documentation of counting, geography, channels and update timing. We would also like to confirm how the district and regional totals in the published sheets were constructed.

The public Connecticut 211 Counts page returns 403 in our research environment. Is there a supported export or report route we should use instead?

Thank you,
[Name and preferred contact details]

## What constitutes success next

The minimum useful forecasting dataset is a dated, consistently defined monthly series by category at a known geography, with release timing and missing/suppressed values documented. An annual report or ranked request list helps discovery but is insufficient for the planned leading-indicator evaluation. Request a small, feasible extract first; expand geography/history only after the definitions and sharing terms are clear.

No forecast refit, new feature-importance claim, intervention recommendation, external message or form submission occurred in this pass. Session decisions and findings are recorded in `handover.md`.
