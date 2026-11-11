# Put this project on GitHub and keep it current

Checked November 11, 2026.

The project is already a local Git repository on branch `main`, connected to:

https://github.com/lmas2019/Final-project---eviction

The local branch has no commits yet. A read-only remote check succeeded and returned no branch references. You do not need to create another repository or add another remote. A Git commit name/email was not configured when checked.

## What is included

Code, dependency files, experiment specifications, planning documents, research findings, handover notes and public download recipes in `config/public_data_requests/`.

Downloaded data, generated outputs, temporary files, virtual environments, credentials and local editor settings are excluded by `.gitignore`. Existing staged data/output entries were removed from the index with `--cached`; local files were preserved. Several staged source files were about 200 MB and would have blocked an ordinary GitHub upload. Root-level Markdown results reports remain included.

**GitHub will preserve the source and written results, not the excluded datasets or generated plots.** Keep local data backed up separately. Scripts and public request recipes support reacquisition, but some manually exported 211 reports and source snapshots cannot be reconstructed from a live URL alone. Raw public-source reuse terms remain separate from repository access.

## First upload: PowerShell commands

1. Open a terminal in the project folder. If necessary:

```powershell
Set-Location -LiteralPath 'C:\Users\lisas\OneDrive - Yale University\Documents\Semester 5\Intro to AI Apps\Final project - eviction'
```

2. Set the author identity for **this repository**. Replace both placeholders before running:

```powershell
git config user.name "YOUR NAME"
git config user.email "YOUR GITHUB EMAIL OR NOREPLY ADDRESS"
```

The email can be your GitHub-verified email or the exact GitHub-provided no-reply address shown in GitHub Settings > Emails. This is commit attribution, not your login/password. These commands do not change your other repositories.

3. Stage the latest files and inspect the upload list:

```powershell
git add -A
git diff --cached --stat
```

The large `data/`, generated `output/` and temporary `tmp/` folders should not appear. Staging selects the version to include; it does not upload anything.

4. Create the first local snapshot:

```powershell
git commit -m "Initial eviction-filing research pilot"
```

5. Upload it to the already configured GitHub repository:

```powershell
git push -u origin main
```

If Git prompts for authentication, use its normal GitHub sign-in flow. Do not enter a GitHub account password as a Git HTTPS password; follow the supported sign-in flow. Do not paste keys/tokens into chat. A read-only remote check worked in this environment, but push permission has not been tested.

6. Refresh the repository page and verify synchronization:

```powershell
git status
git log -1 --oneline
```

Success: the GitHub page shows the new files/commit; `git status` says the branch is up to date with `origin/main` and the working tree is clean. If you change a file afterward, it is normal for status to show a new change.

## After each work session

Review, commit and push new work:

```powershell
git status
git add -A
git diff --cached --stat
git commit -m "Describe what changed"
git push
```

If there is nothing to commit, skip the commit and check `git status` for synchronization. When working across machines or with collaborators, start from a clean working tree and run `git pull --ff-only` before new work. If a pull/push is rejected, inspect the message before changing history; do not force-push to resolve an unexplained rejection.

## Vocabulary

| Command/concept | Meaning |
|---|---|
| Working folder | Files you edit on this computer |
| Stage / `git add` | Select current file versions for the next snapshot |
| Commit | Save a named local snapshot |
| Push | Upload commits to GitHub |
| Pull | Bring remote commits into the local repository |
| `.gitignore` | Exclude local data/artifacts from normal staging |

## References

- [GitHub: adding locally hosted code](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github)
- [GitHub: pushing commits](https://docs.github.com/en/get-started/using-git/pushing-commits-to-a-remote-repository)
- [Git: ignore rules and already tracked files](https://git-scm.com/docs/gitignore)

No commit or push was made as part of preparing this guide. The first upload still requires the author identity, commit and push steps above.
