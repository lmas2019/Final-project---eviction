# Direct dashboard access diagnosis - November 10, 2026

The user can view https://ct.211counts.org/ in their browser. Direct unauthenticated HTTP and HTTPS requests from this environment return 403 with `Cf-Mitigated: challenge` and a Cloudflare "Just a moment..." page. The saved response is a browser challenge, not dashboard HTML, so no public application assets/data-request URLs could be inspected through it. This is an environment-specific access result, not proof the site or data is generally inaccessible.

Evidence: `data/lead_acquisition/211_direct_diagnostic.json` and the corresponding response HTML files. No login, personal browser session, cookies, challenge-solving or proxy circumvention used. No dashboard numerical data acquired in this check.

## Practical next route using the public page the user already sees

The official Connecticut 211 Counts flyer describes a geographic selector (including town/ZIP), date selection, call/web channels and PDF report icons. A detailed report covers categories/subcategories; a brief report covers the selected category. UI may have changed since the flyer.

1. Select New Haven town if available; otherwise retain the exact ZIP geography rather than calling it a tract.
2. Select an explicit date range, record the call/web setting, and select Housing & Shelter or the relevant rent-assistance subcategory.
3. Use a report/download control offered by the page. Prefer CSV/Excel if the current UI offers it; the published documentation specifically verifies PDF reports, not CSV availability.
4. Save the export in the project folder or attach it in chat. We can inspect what it actually contains and extract the published aggregate values. A report may be a snapshot or chart rather than a monthly table; do not promise it provides a usable history before inspection.

Alternative: save only the public dashboard page as HTML (Ctrl+S, HTML only) and provide that file. It may reveal the public application assets and export/data routes; it might not contain the numeric data itself. Do not provide browser profiles, cookies, HAR files, request headers or sign-in data.

Official instructions: https://uwc.211ct.org/wp-content/uploads/2015/01/211counts.pdf

This updates the earlier conclusion that provider contact was necessarily the next step: a user-accessible public report export is a viable route to try first.
