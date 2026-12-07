# Dallas-method input acquisition results

December 1, 2026. Acquired the remaining public New Haven analogues identified in DALLAS_MARTIAN_REPLICATION_PLAN.md. This completes the initial raw input families for a local methodological replication. Sequence construction, source-release timing and model evaluation remain pending.

## Acquired ACS inputs

Official 2017-2021 ACS tables B25013, B25106 and B17015 downloaded and preserved under data/martian_inputs with retrieval metadata and SHA256 hashes. All three extract successfully to the existing 32 pilot GEOIDs. Combined with previously held B25003 and B25070, output/martian_inputs/martian_eight_acs_counts_32tracts.csv contains all eight candidate Dallas-style ACS counts with zero missing cells.

The four renter-householder education groups reconcile exactly to renter households. Rent-burdened and zero/negative-income renter counts are bounded by renter households. Below-poverty families receiving SSI/cash assistance are bounded by below-poverty families. Estimates and original source-cell MOEs are retained in acs_source_cells_with_moes_32tracts.csv. Derived-sum uncertainty still needs review. The original paper's householder/household income wording remains a definition qualification in the replication plan.

## Acquired BLS labor inputs

All ten industry employment series for New Haven metro are acquired, with 118 monthly observations each from January 2017 through October 2026. Series IDs, feature labels and time coverage are in output/martian_inputs/bls_coverage.csv. Levels are thousands of employees, not seasonally adjusted. LAUS metro unemployment is also acquired, with monthly rows from January 2017 through September 2026. October 2025 is explicitly missing in the source and remains missing, leaving 116 numeric observations from 117 monthly rows. No imputation performed.

Original API responses and source metadata are in data/martian_inputs. Normalized long and wide labor tables are under output/martian_inputs. Series identifiers use New Haven metro geography. Boundary/definition continuity and historical revisions require review before constructing an as-of panel.

Official publication structure https://www.bls.gov/sae/additional-resources/list-of-published-state-and-metropolitan-area-series/connecticut.htm. Source URLs for every data file are recorded alongside the originals.

## User-entered 211 workbook preserved

Archived unchanged under data/211_manual using a content-hash filename. Initial inventory identifies 140 rows with entered housing/food/utility counts across 24 ZIPs. This is a scope inventory rather than a completed audit of all 13 categories. The workbook's simplified headers differ from the original template, so future import must read field names. Existing completion-counter formulas appear stale. Preserve all actual values and recompute audit counts from raw cells.

The user reports missing ZIP options and website problems. The reason remains unverified. No anonymity/suppression rule has been established from this evidence. Missing ZIPs will remain unavailable until a source definition or other evidence resolves them.

## Reproduce and next steps

Run .venv/Scripts/python.exe scripts/acquire_martian_inputs.py. It reuses successfully cached downloads. The --labor-only option regenerates labor extracts from saved responses without repeating ACS extraction. Originals are retained. Acquisition summary is output/martian_inputs/acquisition_summary.json.

Next review geographic continuity and publication lags, define chronological folds and horizons, build six-month histories, and compare common-input historical baselines, regression and tree models before implementing the neural architecture. Preserve missing October 2025 unemployment as a source gap and quantify which sequence windows it excludes. The additional 211 series can enter a separate later feature comparison once its full coverage/geography audit is complete.
