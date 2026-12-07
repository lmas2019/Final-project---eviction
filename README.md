# Predicting eviction-filing pressure in New Haven and enhancing access to support

Research project for CPSC 1710, Fall 2026. Two complementary parts:

| Part | Report | Implementation |
|---|---|---|
| 1. Estimate geographic eviction-filing pressure and emerging increases | [Part 1 report](eviction-pressure/REPORT.md) | [Analysis scripts](scripts/), [architecture specification](MARTIAN_ARCHITECTURE_SPECIFICATION.md) |
| 2. Guide users to relevant housing-support resources | [Part 2 report](resource-navigator/REPORT.md) | [Resource navigator and setup](resource-navigator/README.md) |

## Current analysis status

December 7, 2026: the first-seed county comparison, denominator/alert review and completed primary nowcast checks are documented. Three nowcast seeds reveal substantial training variability; the six-month baseline beats all three on held-out tracts. The following-month comparison remains first-seed evidence, with its robustness checks incomplete. The report now incorporates verified results available at the deadline rather than waiting for the full run. Direct ACS subject-table numeric validation remains unresolved.

- [One-page presentation brief](ANALYSIS_PRESENTATION_BRIEF.md)
- [Full first-seed evaluation](MARTIAN_STEP4_EVALUATION_RESULTS.md)
- [Denominator/alert findings](DENOMINATOR_ALERT_REVIEW_RESULTS.md)
- [Completed nowcast snapshot](eviction-pressure/results/nowcast_checks_2026_12_07/)
- [Full-check protocol](martian_step5_v1_spec.json)
- [Project roadmap](PROJECT_ROADMAP.md) and [session handover](handover.md)

The maps and model evaluations are retrospective research demonstrations. Filings are cases, not unique households or completed evictions. No prospective alert service or automated allocation of help has been validated.

## Reproduction and data

See each part's report for setup and commands. Part 1 includes small committed metric summaries and presentation figures under `eviction-pressure/`; full datasets, large outputs, checkpoints and environments remain local. Reproducing the complete model evaluation requires the archived input snapshots and preprocessing outputs; a tested one-command fresh-clone rebuild is not yet available. Live downloads may have revised values.

Part 2 contains its own curated resource data and evaluation examples. Its collaborator-authored report is preserved unchanged.

The older `housing-guide-pilot/` is a separate local prototype with nested Git metadata; it remains local. The shared Part 2 implementation is `resource-navigator/`. Manual source workbooks under `outputs/`, credentials, caches and virtual environments are also excluded from Git. See [GitHub guidance](GITHUB_SETUP.md).

AI coding assistants supported development and drafting; the project team must review results and interpretation. Source-specific reuse terms still apply.
