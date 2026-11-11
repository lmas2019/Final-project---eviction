# Expanded indicator downloads

Completed November 10, 2026. This extends `DATA_ACCESS_AUDIT.md` and `INDICATOR_RESEARCH.md`. Sources were accessed publicly without personal accounts or credentials. No model was fitted in this step.

## What we obtained

| Source family | Actual downloaded coverage | Prepared local outputs | Usefulness and limits |
|---|---|---|---|
| Additional ACS housing/economic indicators | 12 official 2017-2021 ACS tables, all joining to the selected 32 New Haven tracts | Per-table city extracts; combined estimates/MOEs; 20 named measurements | Adds background vulnerability and housing-stock variation. Values were first public Dec 8, 2022, not monthly distress observations. |
| New Haven employment, unemployed count, labor force | Three BLS city/town monthly series, Jan 2017-Sep 2026, 117 observations each | Three cleaned city series, complementing the already-held unemployment rate | Citywide changing context; all have one missing observation. Rates/counts overlap mathematically, so do not include every series indiscriminately. |
| New Haven initial UI claims | 899 weekly rows, Jan 9, 2005-Jun 19, 2022 | City weekly extract and monthly summaries of observed weeks | Historically useful, but does not cover the intended post-2022 structural-feature experiment or current forecasts. |
| New Haven continued UI claims | 182 weekly rows, Jan 5, 2019-Jun 18, 2022 | City weekly extract and monthly observed-week summaries | Same timeliness limitation; weekly counts are not unique monthly recipients. |
| Connecticut initial claims | 2,144 weekly rows, Oct 5, 1985-Oct 31, 2026 | Numeric statewide weekly extract | More recent dynamic context, not a tract-specific signal. Fourteen missing observations retained. |
| Connecticut continued claims | 2,144 weekly rows, Sep 28, 1985-Oct 24, 2026 | Numeric statewide weekly extract | Fourteen missing observations retained; cannot substitute directly for town counts. |
| Zillow city and metro rent indices | New Haven city and New Haven metro, Jan 2015-Sep 2026; 141 nonmissing months each | Original wide rows, monthly rows, 3-/12-month growth candidates | Market-rent pressure, not incumbent tenants' actual rent changes. City and metro are different geographies. |
| Zillow ZIP rent indices | Five provider-labeled New Haven ZIP codes, through Sep 2026; starts vary | Five separate series with missingness retained | Potential smaller-area variation; ZIP-to-tract mapping remains unresolved. Never simply assign one ZIP's value to a whole tract. |

All national ACS downloads and source CSV/JSON responses are retained under `data/expanded_sources/`, together with provenance JSON and SHA-256 hashes. Successful saved source content totals about 911 MB, mostly national bulk ACS tables. Local New Haven extracts are much smaller. The manifest records 24 successful files (including metadata) and three failed requests; that is not 24 independent predictor datasets.

## ACS detail

The 12 added tables are B25064 (gross rent), B17017 (household poverty), B25032 (tenure/building size), B25014 (tenure/crowding), B25004 (vacancy status), B25034 (building age), B22010 (SNAP/disability), B19057 (cash assistance), B25044 (vehicles by tenure), B11005 (children/household type), B07013 (mobility by tenure), and B25074 (income by rent burden).

These add **241 estimate columns with corresponding margins of error**, many of which are related totals or category partitions. Together with the four tables already held, the joined 32-tract table has 263 estimate columns. They are not 263 independent or approved model predictors.

Prepared named measurements cover renter share, median rent, household income and poverty, SNAP/cash assistance, unemployment, moderate/severe rent burden, rental building size, crowding, housing age, vehicle access, children, and residential mobility. Of 20 named columns, one is renter exposure and one is a denominator-quality measure; 18 are contextual candidates. None of these named columns is missing among the selected 32 tracts. Source MOEs remain important despite complete cells; uncertainty on derived ratios has not yet been calculated.

Exact formulas, population universes, and timing are recorded in `output/expanded_indicators/feature_definitions.json`. In particular:

- Poverty, SNAP, income and children measures here describe all households unless explicitly specified; they are not renter-only estimates.
- Mobility is a share of people age 1+ in renter-occupied households, not a rate of renter-household turnover.
- The share of vacant units listed for rent is **not** the rental vacancy rate.
- The vehicle measure is renter-specific. Building age is for all housing units.
- B25074 components are retained for later low-income renter burden definitions; no arbitrary combination was selected automatically.

## ZIP rent coverage

| ZIP | First nonmissing month | Nonmissing months through Sep 2026 |
|---|---|---:|
| 06511 | Jan 2015 | 141 |
| 06510 | Nov 2020 | 71 |
| 06515 | Apr 2022 | 53 |
| 06513 | Aug 2022 | 50 |
| 06519 | Dec 2022 | 45 |

Counts can be shorter than the span because missing months are retained. Growth is calculated from observation periods and not yet shifted by a verified publication delay. Source rows are selected by Zillow's New Haven labels; these are not an official city-clipped ZIP crosswalk. Strict boundary matching and listing coverage need review. Prefer the complete city series for an initial market-context test while investigating smaller geographies.

## What we could not obtain

- **211 historical help-seeking:** public dashboard returned HTTP 403. DataHaven's public discussion did not expose a downloadable historical spreadsheet in the inspected page. No usable 211 series was obtained; no authenticated access attempted and no request sent.
- **HUD CHAS and subsidy stock:** direct program-page retrievals returned empty responses, despite readable indexed descriptions. These are recorded as failed acquisitions, not successful datasets. We did not register for the token-based CHAS API. ACS rent-burden tables supply an accessible first alternative, but are not an exact substitute for all HUD income-limit cross-tabs.
- **Arrears, pre-filing notices, utility distress, provider capacity, and owner/property histories:** no suitable additional local panel secured in this pull. These remain leads or partner-dependent data, rather than silently omitted “available” features.
- **Current town claims:** the downloaded portal archives end in June 2022. A current state series and city employment measures are alternatives for broader context, not replacements for current town initial claims.

## Checks performed

Verified all added ACS tables match the same 32 unique tract IDs. Converted negative ACS sentinels to missing and checked derived shares are between zero and one. Retained original estimates and MOEs. Checked unique observation keys in claims, BLS and rent outputs, actual date ranges, and missing numeric observations. HTML/empty responses are rejected as data. No missing claim count or economic value was set to zero.

The monthly claim summaries describe observed weeks only. Inspect week coverage and boundary months before interpreting them as full-month measures; continued-claim sums are recipient-weeks, not unique people. Source revisions and as-of publication dates have not been reconstructed. All time-varying outputs are observation-date candidate series, not leakage-safe model features yet.

## Reproduce and continue

With the project environment installed:

```powershell
.venv/Scripts/python.exe scripts/fetch_expanded_indicators.py
.venv/Scripts/python.exe scripts/prepare_expanded_indicators.py
```

The first command needs public network access, caches successful originals, and logs failures. The second runs locally using the existing audit's 32-tract selection and denominator table. Machine-readable coverage is in `output/expanded_indicators/coverage_summary.json`.

Next: choose a release-aware observation window after December 2022, reconcile the filing deficit, then assemble candidate features in stages. Start with a small ACS group plus lagged city employment and city rent growth; test the more recent statewide claims separately. Use the older town claims only in a clearly separate historical experiment. Do not mix post-2022 structural releases into predictions dated before their publication.

## Public source references

- [Official ACS 2021 bulk files](https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/data/5YRData/)
- [Initial town claims dataset](https://data.ct.gov/d/twvc-s7wy) and [continued town claims](https://data.ct.gov/d/r83t-9bjm)
- [BLS city employment series API](https://api.bls.gov/publicAPI/v2/timeseries/data/LAUCT095200000000005?startyear=2017&endyear=2026)
- [FRED Connecticut initial claims](https://fred.stlouisfed.org/series/CTICLAIMS) and [continued claims](https://fred.stlouisfed.org/series/CTCCLAIMS)
- [Zillow's published city ZORI CSV](https://files.zillowstatic.com/research/public_csvs/zori/City_zori_uc_sfrcondomfr_sm_month.csv), [ZIP CSV](https://files.zillowstatic.com/research/public_csvs/zori/Zip_zori_uc_sfrcondomfr_sm_month.csv), and [metro CSV](https://files.zillowstatic.com/research/public_csvs/zori/Metro_zori_uc_sfrcondomfr_sm_month.csv)

Retain provider attribution and review each source's reuse terms before redistribution. Public download access alone does not establish a blanket license for a combined data product.
