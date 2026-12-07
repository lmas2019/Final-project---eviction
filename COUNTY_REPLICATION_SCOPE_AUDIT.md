# New Haven County replication scope and coverage

Step 1 completed December 1, 2026. The working replication geography is legacy New Haven County, Census FIPS 09009 using 2020 tract identifiers. This is the county extent discussed with the user. Connecticut's current county-equivalent units are planning regions, so historical tract keys are retained with verified newer ACS links.

## County expansion

| Item | Verified result |
|---|---:|
| Official 2020 TIGER tracts, including water-only area | 199 |
| Land-containing tracts prepared for count forecasting | 198 |
| Existing city-only sample | 32 |
| Additional land-containing tracts prepared | 166 |
| Full observation months in retained filing snapshot | 81 |
| County land-tract/month observations | 16,038 |
| Missing tract/month rows in that retained grid | 0 |
| Tracts with all eight ACS counts, 2017-2021 | 198 |
| Tracts with all eight ACS counts, 2020-2024 | 198 |

Retained observations cover January 2020 through September 2026. The saved source's October 2026 records are updated only through October 10 and remain outside this retained window. The complete row grid establishes coverage of the supplied file. Publisher geocoding, reporting and revision limitations still require disclosure.

All original city tracts are contained within this county frame. New county extracts are saved separately from the city experiments.

## Geographic validation

Used the full official TIGER 2020 Connecticut tract file to verify the county inventory. The earlier generalized boundary file omitted one water-only tract, 09009990000, whose land area and recorded filings are zero. It remains in the all-tract inventory and filing archive, with the land-containing count-model candidate file containing the other 198.

Matched 198 historical tract IDs to newer IDs and checked their town membership with Census's 2022 relationship files. Independently cross-checked the changed county prefixes using 2020 block groups related to 2022 town/planning-region identifiers. Every assignment agrees with the dominant official land relationship. One tract, 09009343101, has a 160-square-meter secondary planning-region fragment, about 0.00095% of its land. It is recorded explicitly rather than treated as a tract split requiring weighted counts.

Twenty-three overlaps between detailed 2020 geometry and generalized 2024 geometry fall below 95%. These comparisons mix geometry products with different simplification and water treatment. They are retained as diagnostics, and the official geographic relationships establish the recoding. The analysis does not use those area ratios to allocate people or cases.

Official files

- https://www2.census.gov/geo/tiger/TIGER2020/TRACT/tl_2020_09_tract.zip
- https://www2.census.gov/geo/docs/maps-data/data/rel2022/acs22_cousub22_tract22_st09.txt
- https://www2.census.gov/geo/docs/maps-data/data/rel2022/acs22_cousub22_blkgrp20_st09.txt

## Renter-denominator exception

Wallingford tract 09009175501 has an estimated zero renter households in 2017-2021 ACS, with a margin of error of 13, and 16 in 2020-2024 ACS. Seven filings occur in the retained 81-month history. Keep its observed counts and ACS inputs in the count-model candidate set. A fixed-2021 rate cannot be calculated for this tract, so that rate-evaluation set has 197 eligible tracts. Explicitly choose the denominator-vintage treatment in the next experiment specification. No fabricated positive denominator is introduced.

## County labor context

The 198 land tracts link to two current planning-region/metro areas.

| Regional context | Tracts | Acquisition |
|---|---:|---|
| South Central Connecticut / New Haven metro | 135 | Existing ten-sector and unemployment series |
| Naugatuck Valley / Waterbury-Shelton metro | 63 | All eleven series newly acquired in this step |

Both areas now have 118 monthly observations per industry series, January 2017-October 2026. Metro unemployment has monthly rows January 2017-September 2026, with the October 2025 value missing in both regions. Original missing markers are preserved. Series units, identifiers, source hashes and acquisition records are retained. Review historical metro-definition continuity and publication lags in the experimental specification.

BLS area definitions https://www.bls.gov/oes/2025/may/ct_counties.htm
BLS series directory https://www.bls.gov/sae/additional-resources/list-of-published-state-and-metropolitan-area-series/connecticut.htm

## Prepared files and next step

output/county_replication_audit contains the 199-tract inventory, 198-tract land subset filing panel, full-count eight-feature ACS files for both vintages, source cells/MOEs, historical/newer tract mapping, tract-to-metro registry and Waterbury-Shelton labor history. Summary and source hashes support verification. Scripts audit_county_replication_scope.py and acquire_county_labor_context.py reproduce preparation.

The next milestone is the replication specification and neural implementation. Use this county frame when defining input histories, availability assumptions, one/two/three-month target horizons, folds, scaling, architecture dimensions and ablations. Existing numerical model results describe the 32-city-tract sample. County training and evaluation will generate a new result set. 211 remains deferred under the user's sequencing decision.
