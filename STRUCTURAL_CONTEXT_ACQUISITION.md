# Structural demographic context: acquisition and modeling decision

November 12, 2026. Acquired official Census ACS 2017-2021 five-year education (B15003) and person-poverty (B17001) national source files, preserved unchanged with URLs, retrieval timestamps, byte lengths and SHA256 metadata under data/structural_context. Reused previously acquired official B23025 employment and B25003 tenure source cells. Extracted the existing 32 pilot tracts, preserving estimates and source-cell 90% margins of error. No missing values in the four derived shares; all are within [0,1]. Unemployment and renter counts independently match the existing pilot inputs. No model refit or ranking change.

## Indicators and interpretation

| Candidate | Definition | Use and qualification |
|---|---|---|
| Person poverty share | B17001_E002 / B17001_E001 | People below poverty threshold / people for whom poverty status is determined. Existing household poverty is a different measure. Compare alternatives instead of adding both automatically. |
| Unemployment | B23025_E005 / B23025_E003 | Unemployed / civilian labor force, age 16+. Structural tract context; retain monthly BLS city unemployment as a distinct changing signal. |
| Less than high school | Sum B15003_E002 through E016 / B15003_E001 | Adults age 25+ without high-school diploma or equivalency. Matches the direction of the screenshot's '< h.s. diploma', not a graduation rate for current students. |
| Renter share | B25003_E003 / B25003_E001 | Renter-occupied / all occupied housing units. Not share of all housing stock and not a measure of payment distress. Existing filing rates already use renter households as exposure. |

These are conceptual counterparts to the 211 map, not verified reproductions: 211 demographic vintage and denominator definitions remain unconfirmed.

## Freshness and historical availability

ACS five-year estimates are released annually and pool 60 months of survey responses. Tract-level one-year estimates are not available. These variables can help describe persistent geographic differences but should not be represented as monthly warning signals. Never interpolate annual estimates into invented monthly observations. Successive five-year windows overlap heavily; yearly differences are not clean annual changes.

The 2020-2024 ACS five-year estimates were released January 29, 2026. This acquisition intentionally uses 2017-2021 to match the existing historical pilot and tract identifiers; it is NOT the latest current-context snapshot. Before a live-map refresh, acquire the newer vintage and explicitly reconcile Connecticut's changed county/planning-region geography and tract identifiers. Do not directly join newer GEOIDs without a crosswalk check. Use verified publication dates for historical as-of joins. Do not revise the fixed renter denominator mid-experiment.

## Modeling next step

Keep these as structural candidates. Add educational attainment and person poverty in a prespecified, small comparison against the existing history-plus-structure model; compare household versus person poverty instead of indiscriminately combining correlated features. Training-only preprocessing and chronological validation remain required. Previous evaluation results have already been inspected; report additional tuning as exploratory and reserve fresh future data for confirmation. Assess emerging-increase alerts and stable high-pressure coverage, not only average rate error. No causal or household-level interpretation.

Source-cell MOEs are retained, but derived-share MOEs have not been computed, including the covariance-sensitive education sum. Small-area estimates can be noisy. model_ready remains false pending availability-date and uncertainty review.

## Outputs and reproduction

- output/structural_context/pilot_four_structural_indicators_acs2021.csv: 32 rows, four shares, geography key and vintage.
- output/structural_context/pilot_source_cells_with_moes_acs2021.csv: underlying estimates and margins of error.
- output/structural_context/manifest.json: definitions, coverage and limitations.
- scripts/acquire_structural_context.py: rerunnable acquisition and validation. Original national downloads total approximately 213 MB; cached downloads reused.

Direct Census API access returned an HTML Missing Key page; Census Reporter mirror returned 403. Official Census downloadable summary files succeeded without credentials.

Official references:
- https://www.census.gov/programs-surveys/acs/guidance/estimates.html
- https://www.census.gov/programs-surveys/acs/news/data-releases/2024/release-schedule.html
- https://www.census.gov/programs-surveys/acs/news/data-releases/2021/release.html
- https://www2.census.gov/programs-surveys/acs/summary_file/2021/table-based-SF/
