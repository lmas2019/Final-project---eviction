# New Haven County ZIP-area coverage audit

December 1, 2026. User requested an explicit comparison of county ZIP codes with acquired 211 data. Reference is the Census 2020 ZCTA-to-county relationship for legacy New Haven County, FIPS 09009. This retains the historical county extent while Connecticut's current Census county equivalents are planning regions.

## Findings

The official relationship identifies 41 distinct nonblank ZCTA codes intersecting the county. The file also has one county area record with no ZCTA identifier, which is excluded from the count. The acquired 211 dataset covers 24 of the 41, or 58.5%. All 24 collected codes match this county reference. There are 17 geographic areas to pursue for broader coverage.

The collected areas contain 515,671 of the 867,469 summed ACS 2020-2024 residents across these full ZCTAs, approximately 59.4%, and 95,469 of 130,728 renter households, approximately 73.0%. These describe summed ZCTA estimates rather than exact county or service-demand coverage. ZCTA 06451 crosses a county boundary, with approximately 99.83% of its land in New Haven County. Land overlap is a diagnostic and has not been used to allocate population or requests.

## Uncollected geographic areas

Town labels are orientation labels rather than assertions that postal service areas equal town boundaries. The Census relationship is the authority for inclusion. See the linked directory for common postal place names.

| ZIP-area code | Common place label |
|---|---|
| 06418 | Derby |
| 06437 | Guilford |
| 06443 | Madison |
| 06450 | Meriden |
| 06451 | Meriden |
| 06460 | Milford |
| 06461 | Milford |
| 06471 | North Branford |
| 06472 | Northford |
| 06473 | North Haven |
| 06477 | Orange |
| 06478 | Oxford |
| 06483 | Seymour |
| 06488 | Southbury |
| 06492 | Wallingford |
| 06762 | Middlebury |
| 06770 | Naugatuck |

## Codes reported unavailable in 211

06501-06509 and 06520-06523 have no separate ZCTA in the county reference. Census explicitly states that valid postal ZIPs do not all have a corresponding ZCTA. ZCTAs may represent standard, institutional, organization-specific or PO-box ZIPs. Therefore no absence alone establishes a postal code's type or the reason it is missing from the 211 interface. We have no verified 211 suppression rule for these codes. Preserve their reported absence separately from the 17 uncollected ZCTAs above.

The earlier reference to up to 79 ZIP slots was a template capacity and reflected postal-list expectations. The verified geographic analysis frame currently contains 41 Census ZIP areas. Do not call all postal codes outside this frame zero-demand or nonexistent.

## What the available data supports

The 24 collected areas each have six monthly housing-and-shelter counts after the four already-verified 06716 PDFs were incorporated. There is one remaining Other-category cell missing for 06518 in August. These observations support a 24-area exploratory analysis with explicit incomplete county coverage. Complete county coverage would require pursuing the 17 uncollected areas and checking source availability.

ZIP coverage alone leaves a second task. Our existing fitted tract models cover the City of New Haven. A county ZIP-level filing model requires filing outcomes and all feature geographies aligned to the intended ZIP-area frame. This audit resolves the collection-universe lookup and supplies the exact coverage list for that alignment work.

## Files and source evidence

- output/zip_county_audit/county_zip_coverage_comparison.csv contains all 41 codes, acquisition status, monthly completeness, ACS denominator context and cross-county flag.
- output/zip_county_audit/missing_county_zip_areas.csv contains the 17 geographic gaps.
- output/zip_county_audit/comparison_summary.json preserves counts and qualifications.
- data/zip_county_audit preserves the official national relationship file and retrieval/hash metadata.

Official relationship https://www2.census.gov/geo/docs/maps-data/data/rel2020/zcta520/tab20_zcta520_county20_natl.txt
Official layout https://www.census.gov/programs-surveys/geography/technical-documentation/records-layout/2020-zcta-record-layout.html
Official ZCTA explanation https://www.census.gov/programs-surveys/geography/guidance/geo-areas/zctas.html
Postal-place orientation directory https://www.ciclt.net/sn/clt/capitolimpact/gw_ziplist.aspx?ClientCode=capitolimpact&FIPS=09009&StFIPS=&StName=ct&State=ct
