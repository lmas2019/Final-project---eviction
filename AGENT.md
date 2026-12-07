# Project guidance

## Purpose
Build a research pilot that helps housing-support organizations in New Haven understand geographic eviction-filing pressure and, where data supports it, gaps in legal support. The original concept is in `project_brainstorming.md`; the current specification is in `PROJECT_PROPOSAL.md`, the initial working plan is in `PILOT_PLAN.md`, and session status is in `handover.md`.

## Working defaults
- Start with a reproducible descriptive analysis and transparent baselines. Add machine learning only when data volume, labels, and out-of-time evaluation support it.
- Choose geographic resolution from compatible observed outcomes and predictors. Current user-approved choice, December 1, is census tract/month for the Dallas replication because acquired filings and ACS join directly. Revisit ZIP-level analysis for the later 211 extension when compatible outcome data is established, and document each geographic change.
- Forecast next-month filing counts or rates. Keep service-gap analysis separate unless representation or service-use data is verified.
- Treat filings as cases, not unique households, completed evictions, or homelessness. Document repeat filings and source exclusions when known.
- Do not call absence of recorded representation absence of help. Distinguish representation, eligibility, provider location, capacity, intake, and unmet demand.

## Data and privacy
- Prefer public aggregate data; do not collect tenant names, docket-level addresses, or individual risk scores for this pilot.
- Keep original downloads unchanged and record source URL, retrieval date, coverage, geography, license or terms, and revisions.
- Never invent missing values or label synthetic data as observed. Keep any demonstration data clearly separate.
- Use renter-occupied households as the denominator for filing rates when available; verify denominator vintage and geographic compatibility.
- Document missing geography, suppression, reporting delays, ACS uncertainty, boundary changes, and pandemic-era policy shifts.
- Keep credentials and restricted partner data out of version control. Obtain an agreed data-handling process before accepting restricted data.

## Current user sequencing

- As of December 1, 2026, prioritize completion of the Dallas MARTIAN methodological replication using filing history, labor statistics and ACS. Bring 211 into a separate incremental-value experiment after that milestone. Preserve acquired 211 data and audits.

- Correct author source is https://github.com/maryam-tabar/MARTIAN. with trailing period, recovered December 1. Use MARTIAN_ARCHITECTURE_SPECIFICATION.md and martian_architecture_v1_spec.json. The exact source uses LSTM16, asymmetric branch outputs4/1/1, sigmoid fusion and two ACS definitions refined from earlier count approximations. Missing myutils behavior requires documented reconstruction.

## Modeling and evaluation
- Define the prediction date, outcome window, and information actually available at prediction time before fitting models.
- Use chronological train/validation/test periods and rolling evaluation. Fit preprocessing on training data only.
- Compare against last-month, seasonal-naive when available, and trailing-average forecasts. The user selected regression; begin with a small linear regression on filing rates. Count regression is an alternative. Explain and report handling of negative linear predictions.
- Report MAE and count deviance where appropriate; use suitable exposure handling for count models. Avoid accuracy as the main metric for rare events.
- Evaluate geographic error and rank stability; use precision/recall at an agreed outreach capacity only if prioritization has a defined target.
- Do not train a model to reproduce an invented service-gap threshold and present that as evidence of unmet need.
- Do not infer causal effects of legal counsel from observational associations.


## Product boundaries
- Maps must show period, geography, denominator, missingness, source, and limitations. Distinguish observed values from forecasts.
- Use the output for human-reviewed planning and supportive outreach, never tenant screening, eligibility denial, or automated allocation of legal help.
- Describe geographic patterns without labeling residents or neighborhoods as inherently risky.
- A retrospective prototype is not evidence that deployment prevents eviction or homelessness.

## Collaboration
- Preserve original brainstorming notes. Clearly mark proposals and unverified assumptions.
- Make small, reviewable changes and explain what changed and how it was checked.
- Read `PROJECT_ROADMAP.md` and the latest `handover.md` when resuming work.
- Update `PROJECT_ROADMAP.md` whenever plans change, tasks are executed, new evidence appears, or scope grows. Record affected task status, evidence, dependencies, next action, review date and a dated change-log entry. Keep `PILOT_PLAN.md` linked to the current roadmap and summarize session outcomes in `handover.md`.
- This requested file is named `AGENT.md`. Some coding tools automatically load `AGENTS.md` instead; do not assume this file is automatically loaded.
