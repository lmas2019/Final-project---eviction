# User-exported New Haven County 211 report

Inspected November 11, 2026. The latest user-provided `Detail_Report.pdf` explicitly labels **New Haven County, CT**, covering **November 11, 2025–November 10, 2026**. This differs from the earlier file read under the same Downloads filename, which had an all-ZIP label and different date window. The county version is now preserved separately with a SHA-256 hash.

This is the first directly user-exported county report in the project. Its 227 reported percentage observations are saved in `output/acquired_leads/211_new_haven_county_report_extract.json`, with page numbers and literal percentage labels. The original is `data/lead_acquisition/211_new_haven_county_2025-11-11_to_2026-11-10.pdf`. Rendered all-page overview and detailed housing/utility pages were inspected.

## Relevant reported figures

| Measurement | Reported value | Denominator / interpretation |
|---|---:|---|
| Housing & Shelter | 27.8% | Top-level request-category share |
| Rent assistance | 11.3% | Share within Housing & Shelter |
| Rent assistance — UNMET | 79% | Source-reported unmet percentage for that subcategory; exact definition still to confirm |
| Shelters | 52.1% | Share within Housing & Shelter |
| Low-cost housing | 18.0% | Share within Housing & Shelter |
| Landlord/tenant issues | 5.5% | Share within Housing & Shelter |
| Utilities | 2.9% | Top-level request-category share |
| Disconnection protection | 4.5% | Share within Utilities |

These are three different kinds of percentages. **79% is not the proportion of county households at risk, and 11.3% is not the proportion of all requests seeking rent assistance.** The source's UNMET label does not by itself establish that no assistance was ultimately received or that all other requests were successfully resolved.

The PDF header prints 260,132 calls and 513,167 requests. These totals are preserved as printed but **not used to calculate county/subcategory counts**: their scope needs checking because their scale is close to the earlier all-area export. The county-specific report label is confirmed; whether its headline counters update with geography is not independently confirmed. No exact counts were reconstructed from rounded percentages.

Values displayed as `<1%` remain bounded/unknown rather than being replaced by zero. Reported `0%` is retained as a rounded percentage, not proof of zero underlying cases. The extract includes all categories but does not infer individual needs, service receipt or interventions.

## What this enables

The public dashboard export route works through the user's browser. We can parse its reports, inspect relevant request categories and preserve evidence. This is a useful county-level snapshot, but **not a monthly time series** and not New Haven city or tract data. It cannot demonstrate an increase over time or serve as a historical tract predictor on its own.

## Small next export to test

Before asking the user to export a long history, test one **complete calendar month** and one New Haven city/ZIP geography with display set to **counts** if offered. For example, October 1–31, 2026. Record geographic selector, exact date range and call/web setting. Compare headline counters with the all-area view for that same period to establish whether they respond to geography.

If the exported report preserves exact category counts and chosen geography/date, we can specify a consistent monthly collection process. If it still exports rounded percentages, seek an export/table showing exact counts rather than silently estimating them. ZIP-based data must remain ZIP data until a justified geographic mapping exists.


## Complete October 2026 export received - November 11, 2026

User supplied Detail_Report_Oct26.pdf. Confirmed all nonblank pages label New Haven County, CT and October1?31,2026. Archived unchanged as data/lead_acquisition/211_new_haven_county_2026-10-01_to_2026-10-31.pdf; parsed227 literal percentage observations with scripts/extract_211_detail_report.py into output/acquired_leads/211_county_2026-10-01_to_2026-10-31_extract.json. Housing page rendered and visually checked. Header prints25,652calls and60,937requests; counter geography/channel scope remains unconfirmed.

Housing/shelter24.5% of requests; rent assistance11.7% within housing; reported rent-assistance UNMET88%; utilities4.1% of requests; landlord/tenant issues6.4% within housing. This confirms monthly-window PDF export works, but it still exports rounded percentages rather than exact category counts and still has county rather than city/ZIP geography. Do not estimate exact counts from percentages. October is contained in the earlier annual window, so comparing88% with annual79% is not a month-over-month trend or independent comparison. UNMET definitions and small denominators remain unresolved.

Before collecting many reports, verify whether count mode is preserved in another export or whether exact counts appear in an available table/hover. If only shares are available, label a future series as category composition, not absolute demand: a share can rise because other requests fall. County series could be broad temporal context, not tract-specific evidence. October also postdates the current model's September2026 outcome cutoff; one new month does not support fitting or evaluation.


## Exact-count export and automation update

November11,2026: Count-mode PDF supplied and parsed. Housing4256,rent498,utilities709,selectedcategorytotal17363 versusheaderrequests60937. Use exact sourcecategorycounts; do not reconstruct fromshares orusetheheaderdenominator. See211_COLLECTOR_README.md for the new parser,offlinechecks,resumablequeue and liveaccessblock. FreshEdge probe stillCloudflare403. Collector liveadapter remainsdisabled/unconfigured;monthlybrowserautomationnotyetverified. Data remainscounty-level,nottract.
