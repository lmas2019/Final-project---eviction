# Prospective validation: December 2026–May 2027

The next step is a six-month research shadow evaluation. Existing inspected outcomes cannot provide an untouched test. The model and rules are registered on November 11, 2026; no future forecast or outcome is fabricated. The local eligible panel ends September 2026, so the first December forecast still requires complete October 2026 tract filings and dated source evidence.

The classifier and both historical-probability baselines are fitted once at registration and frozen for this window. Future model inputs change as observed filing history arrives; coefficients, feature scaling, historical baseline probabilities, geographic universe, ACS context and event definition remain fixed. This deliberately differs from the earlier retrospective monthly-refit experiment. It tests this registered frozen-model policy and must not be described as validation of an adaptive retraining system.

The first forecast must be issued during November, strictly before December 1, 2026 at midnight Eastern. Each later forecast follows the same preceding-calendar-month rule. Late or incomplete inputs mean an unissued month; the tool refuses backdating. The current November month is not retrospectively added as a future test.

## What is locked

See `prospective_validation_v1_spec.json` and `output/prospective_validation_v1/registration.json`. The registry preserves training rows, original script/specification and selection snapshots, portable model coefficients/scaling, fixed tract context, and SHA-256 hashes. No model tuning, correction or ACS vintage change occurs during these six origins. Training still relies on historical revised snapshots and assumed past availability; registration does not remove that limitation.

Primary outcome: a monthly filing increase of at least two cases AND two per 1,000 fixed renter households above the forecast's frozen three-month historical reference. Primary score: Brier, paired with the frozen pooled historical probability on identical scored rows. Log loss, fixed calibration bins, and illustrative top-three/top-five event capture are secondary. Geographic ranks from pooled probabilities are all tied and have no spatial warning interpretation. This is not a service-allocation rule.

## Check readiness without changing files

```powershell
.venv/Scripts/python.exe -B scripts/prospective_validation_v1.py status
.venv/Scripts/python.exe -B scripts/prospective_validation_v1.py review
```

The status derives from actual issuance/scoring artifacts. `planned_origins.csv` records the plan at registration; it is never rewritten as a live status file.

## Prepare a dated source snapshot

For issuance, provide an unchanged raw aggregate source file, a derived CSV containing only `GEOID,month,cases`, and a separate metadata JSON. The templates in the registry contain headers/empty fields, not synthetic observations. Create new working copies to populate them. The software archives the supplied bytes and checks hashes, timestamp ordering, declared completeness and all 32 registered GEOIDs for every required month. It cannot independently certify a human completeness declaration or verify an unsupported publication date.

Metadata requires `source_url`, `raw_sha256`, `normalized_sha256`, timezone-aware `retrieved_at` and `available_at`, `complete_months`, `reviewed_complete: true`, and nonempty `completeness_evidence`. Record the actual retrieval/availability evidence. Leave unknown publisher update times unknown. Explain suppression, omissions, scope and compatibility with the registered tract geography. Missing tracts are not automatically zeros.

For target month t, complete filings are required for t-2, t-3, t-4 and t-12. For December 2026 these are October, September and August 2026 plus December 2025. The tool constructs lagged and seasonal features from those counts and combines them with the frozen structural context. Do not substitute city, county or ZIP counts for tract counts. No network refresh or collector is scheduled by this setup.

Example command structure, once real reviewed inputs exist:

```powershell
.venv/Scripts/python.exe -B scripts/prospective_validation_v1.py issue --target 2026-12 --filings path/to/new_normalized_filings.csv --raw path/to/new_original_source.csv --metadata path/to/new_source_metadata.json
```

## Score only after a complete outcome is available

After the target month ends, use a new reviewed-complete snapshot with that month's 32 aggregate tract counts. The tool scores against the issued forecast's stored reference and records the first accepted outcome vintage. Actual availability evidence governs future scoring; no assumed release date licenses an early or partial outcome. No score can be created for an unissued forecast.

```powershell
.venv/Scripts/python.exe -B scripts/prospective_validation_v1.py score --target 2026-12 --filings path/to/new_outcomes.csv --raw path/to/new_outcome_source.csv --metadata path/to/new_outcome_metadata.json
```

Read-only `review` reports pooled Brier and the paired difference across available scored rows, explicitly listing missing months. Do not tune on interim results. Complete the descriptive review after May 2027 outcomes are available, disclosing every unissued/unscored month. Six dependent monthly observations in one city are limited evidence even if scores improve.

## Preservation

Registration, forecast and score destinations are exclusive-create and refuse reuse. Sources and prior results are never deleted or overwritten. All source archives remain local. No scheduler, external message, publication or operational allocation is enabled. Existing inspected retrospective work is preserved separately.
