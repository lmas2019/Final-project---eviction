# 211 monthly collector and geography decision

November 11, 2026. User requested automated collection instead of manually exporting more months.

## What is built, and what is blocked

Built a resumable browser-collection program, exact-count/percentage PDF parser, immutable source archive, monthly queue and validation checks. **The live dashboard adapter is not configured or end-to-end verified.** A fresh unsigned-in Edge browser was actually tested; it received HTTP 403 and a Cloudflare verification page. No automated challenge solving, browser-profile access or private endpoints used. No additional monthly reports were collected automatically.

`211_collector_config.json` deliberately disables live collection until actual public UI selectors can be inspected and verified. This prevents a script from claiming success with incorrect dates, stale reports or fabricated selectors. Current proposed queue: January 2023–October 2026, subject to available source history; October is imported, leaving 45 pending months. These are collection targets, not claimed available data.

## New count report: usable exact observations

The supplied October 1–31, 2026 New Haven County count report contains:

| Metric | Exact reported count |
|---|---:|
| Selected top requests, summed across 13 categories | 17,363 |
| Housing & Shelter | 4,256 |
| Rent assistance within housing | 498 |
| Landlord/tenant issues within housing | 271 |
| Utilities | 709 |
| Disconnection protection within utilities | 40 |

Housing subcategories reconcile exactly to 4,256; utilities reconcile to 709. Top categories sum exactly to the printed selected total of 17,363. The header prints **60,937 requests**, so it is a different counter from the selected category total. Do not use it as the denominator for county category shares. Its exact geographic/channel scope is still unconfirmed.

Some other source subtotals do not reconcile: Employment & Income children sum to 1,571 versus a printed parent total of 1,573. The parser retains discrepancies as quality flags rather than manufacturing records or changing counts. Imported report records have `model_ready: false` pending definition and coverage checks.

Counts are **requests**, not unique people/households, delivered assistance or evictions. UNMET remains a rounded source-defined percentage; no exact unmet count is inferred from 88% of 498.

## Does it provide tract-level information?

**No.** This report is explicitly for New Haven County. It provides a changing county-level context measure, not observations for the City of New Haven or any of its 32 pilot tracts. We must not assign the same county count to all tracts and describe it as local distress evidence.

The public dashboard documentation describes ZIP, town and other regional groupings; no census-tract reporting option has been verified. ZIP data, if obtainable, is finer than county but still not tract data. Splitting ZIP totals across tracts with a renter-population crosswalk would produce modeled allocations based on assumptions, not measured tract demand. It would not establish where within a ZIP requests arose and should not be the first pilot approach.

Practical design: use a verified county or city request series as broader time context, show it at its original geography, and test whether it adds forecast value. Continue to use actual tract filings and dated tract context for tract differences. Direct tract-level help-seeking requires a source-published aggregate feed at that geography; we are not seeking individual addresses to construct it.

## Run locally

Dependencies are pinned separately in `requirements-211-collector.txt` and installed in this project's `.venv`. Browser selection is controlled by `browser_channel` in `211_collector_config.json`, now set to `chrome` at the user's request. Context is fresh and unsigned-in, never the user's usual browser profile. The earlier failed probe used Edge; Chrome access has not yet been verified.

```powershell
# See which months remain; works without network or browser access.
.venv/Scripts/python.exe scripts/collect_211_reports.py --plan

# Import any supplied report and retain its exact bytes/hash.
.venv/Scripts/python.exe scripts/parse_211_report.py 'C:\Users\lisas\Downloads\Detail_Report_Oct26_count.pdf'

# Verify parsing and collector validation on the real report.
.venv/Scripts/python.exe scripts/verify_211_collector.py
```

## One-time public browser setup, not manual monthly exports

To inspect controls through a browser that a human can verify, the following optional command opens **a new isolated browser**, waits for the user to operate the public verification/filter UI, then saves the public page HTML and a control inventory. It does not export a month or use existing signed-in sessions. Run in an interactive terminal:

```powershell
.venv/Scripts/python.exe scripts/collect_211_reports.py --inspect --headed --manual-setup
```

Set the public dashboard to the desired geography and Count display; open its custom date controls, then press Enter in the terminal. This saves `output/211_collector/public_dashboard.html` and `public_controls.json`. If verification still blocks access, the script stops and records the reason. Browser verification is user-operated; the collector does not bypass it.

Those files let us configure and verify the exact date/apply/export controls in `211_collector_config.json`. No guessed selector has been enabled. A one-month live test must then pass date/geography/count-mode and category-total checks before a multi-month run. If repeated fresh-browser verification prevents collection, a publisher-approved export route is required; this script does not promise to overcome that restriction.

Once verified, normal usage is:

```powershell
.venv/Scripts/python.exe scripts/collect_211_reports.py --max-months 1
# After checking that first live result:
.venv/Scripts/python.exe scripts/collect_211_reports.py --max-months 45
```

The run skips validated completed months, pauses between requests, stops on verification errors, and quarantines mismatched reports. Failed/missing months remain missing, not zero. Date substitution acts on UI input controls, never PDF text or numeric data. There is no background schedule or external outreach.

## Outputs and verification

- `data/211_collector/reports/`: immutable PDFs named by geography, date, mode and hash.
- `output/211_collector/parsed/`: literal counts/shares, original labels, quality checks and provenance.
- `output/211_collector/collection_plan.json`: complete/pending month queue.
- `output/211_collector/browser_probe.json`: actual failed fresh-browser probe.
- `output/211_collector/last_run.json`: per-run completion or blocking reason.

Offline checks verify actual report values, the separate selected/header totals, a source subtotal discrepancy, leap-year month boundaries and rejection of wrong dates/geography/display mode. Live collection remains unverified and disabled. No model refit or allocation/intervention recommendation was made.
