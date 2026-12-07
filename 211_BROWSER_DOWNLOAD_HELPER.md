# Browser-assisted 211 collection: one-report test

This helper runs in the public dashboard tab the user already has open. It sends one same-origin POST using the verified ZIP 06716 / September 2026 payload. The browser handles its own existing site session; the helper never reads or exports cookies, tokens, browser profiles, or unrelated page data. It sends no information to another host and does not solve or bypass a challenge. Close/refresh removes its panel. A failed request stops without retries.

## Run

1. Open https://ct.211counts.org/ in the browser where the dashboard works.
2. In PowerShell, copy this reviewed project script to your clipboard:

```powershell
Get-Content -LiteralPath 'C:\Users\lisas\Projects\Final project - eviction\scripts\211_browser_download_helper.js' -Raw | Set-Clipboard
```

3. In the dashboard tab, press F12, choose Console, paste, and press Enter. Only run the local script you have reviewed. If the browser prevents pasting, do not change browser security settings; report that message so we can use a different setup route.
4. A small panel appears at bottom right. Click **Download test report** once.
5. Check Downloads for `211_ZIP06716_2026-09_count_TEST.pdf`. Send it back for validation. A PDF signature alone does not verify the dates, geography, or figures. If download is blocked, report the message rather than repeating requests.

Expected content from the supplied reference: FOR ZIP CODES: 06716; September 1?30, 2026; selected top-category total 92; housing 12; rent assistance 2; landlord/tenant 2; utilities 5. Header counters are not ZIP totals.

## Scope and next gate

This is a single-report experiment, not a bulk collector. No additional ZIP mapping has been verified. After validating this download, obtain the dashboard's ZIP identifier lookup and add a paced queue, a download manifest, explicit completion tracking and resume support. Never guess other IDs from ZIPs or mark a requested download as a validated observation. Browser automatic-download permissions and session expiry may affect batching. Keep downloaded reports at ZIP geography, separate from tract measurements.


## Three-month trial (after successful September test)

The September 2026 test succeeded after the user completed normal site verification. All 15 normalized pages matched the original report. The new `scripts/211_browser_batch_helper.js` requests June, July and August 2026 for the ONLY verified ZIP mapping: 06716 -> 6741. These are trial targets, not acquired or verified observations.

Copy the batch helper:

```powershell
Get-Content -LiteralPath 'C:\Users\lisas\Projects\Final project - eviction\scripts\211_browser_batch_helper.js' -Raw | Set-Clipboard
```

Close the old helper panel. Paste into the 211 page Console and press Enter. Click Start / resume. Check each named PDF in Downloads and click File is in Downloads - continue only after it has saved. If Chrome prompts about multiple downloads, review its site-specific download prompt. If no file saves, use File missing instead of confirming it. A five-second pause precedes each request. Close cancels further work. On HTTP errors or non-PDF responses, collection stops without retry; complete any normal site verification yourself before manually resuming.

Progress is stored in this browser's localStorage at the 211 site, not in a file or our project. Do not clear site data or switch browsers expecting it to follow you. Re-pasting the helper restores its queue. Awaiting downloads must be confirmed or explicitly requested again. Confirmed files are skipped. Use Save progress manifest to download filenames, hashes, timestamps and status; it contains no credentials. Keep this with the three PDFs and share their paths for content validation. A manifest export is not currently importable. Local progress could disappear if site storage is cleared; keep downloaded files and the manifest.

The helper verifies PDF signatures and records SHA256, but cannot yet validate PDF text. Saved files remain saved_unvalidated until Python checks geography, full calendar dates, counts and duplicates. No further ZIP IDs or county-wide collection are enabled. Internal ZIP lookup discovery remains a separate next step; no guesses or broad network scraping.
