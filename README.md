# New Haven eviction-filing pilot

Start with [the proposal](PROJECT_PROPOSAL.md) and [session handover](handover.md).

[Three-month total results](THREE_MONTH_MODEL_RESULTS.md) now test a separate cumulative-pressure forecast. Regression improves equal-tract rate MAE slightly, but not case-count error or the five-window non-overlapping comparison. No bias correction was applied; original monthly forecasts remain unchanged.

[Missed-increase follow-up](MISSED_INCREASE_FOLLOWUP.md) now separates short spikes, sustained rises, reporting-gap limitations and delayed warnings. Forecasts remain uncorrected; this analysis does not change models or the monthly target.

**Latest analysis:** [tract-level errors and missed increases](TRACT_ERROR_ANALYSIS.md). Forecasts remain uncorrected at the user's request. Diagnostics separate rate/count errors, direction warnings and prediction of increase magnitude; no new model was fitted.

**Current result:** [bias-correction analysis](BIAS_CORRECTION_RESULTS.md) documents a validation-selection timing fix and exploratory calibration. Current experiment output is `output/panel_experiment_v2/`, with maps under `output/map_atlas_v2/`; original v1 files are archived historical outputs. `run_panel_experiment.py` now defaults to v2 and checks validation-label availability before evaluation begins.

The [retrospective map atlas](output/map_atlas/ATLAS.md) now compares observed geocoded filings, the six-month baseline, and the selected regression across 19 evaluated months. Start with [September 2026 rates](output/map_atlas/2026-09_rates.png) and [case counts](output/map_atlas/2026-09_counts.png). Run `scripts/build_map_atlas.py` to render from saved results and `scripts/verify_map_atlas.py` to check the map data. These are local research figures, not a live risk service.

[Tract-model results](PANEL_MODEL_RESULTS.md) report the completed exploratory OLS/ridge comparison. The six-month historical baseline remains slightly better on primary MAE. [Live-update assessment](LIVE_UPDATE_ASSESSMENT.md) estimates a monthly map plus optional weekly regional monitoring; no automated service has been activated. Experiment outputs and the chart are in `output/panel_experiment/`.

[Candidate panel notes](MODEL_PANEL_NOTES.md) explain the current geographic/timing alignment. `output/model_panel/` contains 1,440 tract-month rows, feature-group eligibility, timing provenance and reconciliation diagnostics. Run `scripts/build_model_panel.py` and `scripts/verify_model_panel.py` with the project environment. Publication lags are explicit research assumptions; revised snapshots are not historical as-of releases. No new panel model has been fitted yet.

[Expanded data-pull results](DATA_PULL_RESULTS.md) document the additional ACS, BLS, claims and Zillow downloads. Candidate extracts and definitions are under `output/expanded_indicators/`; these have not yet been converted to release-aware model inputs. Use `scripts/fetch_expanded_indicators.py` to fetch/cache sources and `scripts/prepare_expanded_indicators.py` to reproduce the local extracts.

See [the November 10 data-access audit](DATA_ACCESS_AUDIT.md) for verified tract joins, ACS access, monthly BLS data, and remaining gaps for an early-warning map. Run `.venv/Scripts/python.exe scripts/audit_data_access.py` to obtain the audit inputs (public network access required), then `.venv/Scripts/python.exe scripts/build_access_audit.py` to reproduce checks locally. The audit does not refit the city model.

The first executable experiment forecasts **citywide monthly case counts**, a smaller feasibility step toward tract-level filing rates. It does not yet forecast neighborhood service needs.

## Run locally in PowerShell

```powershell
uv --cache-dir .uv-cache venv .venv
uv --cache-dir .uv-cache pip install --python .venv/Scripts/python.exe -r requirements.txt
.venv/Scripts/python.exe scripts/run_pilot.py
```

The included aggregate source extracts are under `data/raw/`. The adjacent source JSON files record download locations and transformations. CTData's city extract retains only city/date/type/filing count fields. No tenant names or addresses are collected. The unmodified Connecticut monthly download is retained separately. Source terms still need review before redistribution.

Outputs include `output/PILOT_RESULTS.md`, metrics, monthly totals, holdout predictions, coefficients, a data audit, rolling validation, and a chart. The experiment uses a fixed chronological split and an explicitly assumed reporting lag; it does not issue a live forecast.

To refresh the public inputs with network access, run `.venv/Scripts/python.exe scripts/fetch_data.py`. This can change the data vintage; preserve current results before refreshing. The CTData snapshot URL is dated; the Eviction Lab URL can be revised despite its older filename.

The Census API response saved under `new_haven_2020_tract_renters.response.html` is a Missing Key error page, not usable Census data. No denominator has been acquired. The CTData `tract.geojson` and `town.geojson` files came from `https://evictionmap.ctdata.org/data/geojsons/` on November 2, 2026; boundary vintages are unverified and these files are not used in the city model.

AI assistance was used for planning, data-source discovery, and implementation. Review the analysis and credit tools in course submissions.
