# GitHub synchronization

Active local repository: `C:\Users\lisas\Projects\Final project - eviction`, outside OneDrive.

Remote: https://github.com/lmas2019/Final-project---eviction

December 7, 2026: fetched all remote branches and fast-forwarded local `main` to the collaborator's `resource-navigator` work at `89f65ec`. The current synchronization includes the uncommitted analysis accumulated since the initial upload and the new Part 1 report. The collaborator's report is `resource-navigator/REPORT.md`; Part 1 is `eviction-pressure/REPORT.md`.

## Included and local-only files

Tracked source includes analysis scripts, experiment protocols, dependencies, documentation, the resource navigator, and selected small report metrics/figures. Credentials, raw data, large generated outputs, model checkpoints and environments remain excluded. The older nested-repository `housing-guide-pilot/` is retained locally; the shared current implementation is `resource-navigator/`. Manual workbooks under `outputs/` also remain local.

GitHub is not a backup of the excluded data. Keep source snapshots and manually collected reports backed up separately. A fresh clone needs those artifacts restored or reacquired before a full model rerun; the committed report summaries support review without training.

## Routine use

Start from a clean working tree and fetch changes:

```powershell
git status
git fetch origin
git pull --ff-only
```

After reviewing local changes:

```powershell
git add -A
git diff --cached --stat
git commit -m "Describe the change"
git push origin main
git status --short --branch
```

If a collaborator works on another branch, inspect its log/diff before merging it. Do not force-push to resolve a rejected update. Never stage API keys or environment files. Running a local model creates ignored outputs; commit reviewed report updates separately after checks pass. This workflow uploads repository files; it does not deploy a public website.
