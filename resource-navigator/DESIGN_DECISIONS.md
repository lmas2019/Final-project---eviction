# Resource navigator: design decisions

A running log of decisions made while reviewing `resource_review.xlsx`. Newest at the bottom.

## Resource database

- **Source:** `NEW_HAVEN_HOUSING_SUPPORT_DIRECTORY.md` (checked Nov 10, 2026), reviewed one resource at a time against each provider's website (starting Nov 27, 2026).
- **Eviction Prevention Fund (EPF 2.0)** gets its own row (#44), separate from EvictionHelpCT and DOH, because people behind on rent may need it without needing a lawyer.
- **Multi-program organizations** (e.g. CAANH) stay as one row in the review sheet. Split them into separate programs when we build the chatbot's resource file, so the chatbot can give program-specific contacts (e.g. CAANH energy line for a utility shutoff).
- **Internal-only info:** contact details that shouldn't be shown to residents (e.g. CAANH's social-media email) are kept in "Additional notes" marked `INTERNAL:` and excluded from the chatbot.

## Accessibility score

- Three factors, each rated 1-3, summed to 3-9: **Direct access**, **Capacity**, **Clear next step**. Definitions are on the sheet's "Rating guide" tab.
- **Clear next step:** 3 = any self-service step (phone call, walk-in, intake form, application, screening tool) that directly starts access to the provider's own services; 2 = contact info that only gives information or refers elsewhere (general contact form, referral hotline, "call 211"); 1 = no contact info. Clear instructions that route through 211 stay at 2, because 211 is a barrier to entry (e.g. Leeway).
- **Capacity:** "not stated or unclear" = 2, which is the usual case. Referral/information services where capacity isn't a constraint = 3.
- **Languages** is a displayed tag, **not** part of the score.

## How the chatbot uses the database

- **Never hide a matching resource; only rank.** Order: fit to the person's situation first, then (proposed, not yet decided) resource type (Direct support → Referral / navigation → Information / self-help), then accessibility score.
- **Resource type** column: Direct support, Referral / navigation, or Information / self-help.
- **Show in** column: "Chatbot + directory" or "Directory only". Directory-only resources appear in the website's browseable directory but are never suggested by the chatbot (e.g. Yale Housing Clinic: no way for residents to contact it).
- **Service area** is tracked per resource (towns or ZIPs) so the chatbot can ask for a town/ZIP and check eligibility (e.g. NHLAA's 22 towns, EvictionHelpCT's four ZIPs).
- **Shelter goes through 211.** Most New Haven shelters (Columbus House, New Reach, CCA so far) require people to contact 211 first for a CAN assessment and referral/placement. For shelter needs, the chatbot should lead with 211 rather than individual shelter phone numbers, and can mention the providers 211 may connect them to. Where a provider says to, the chatbot can tell people to **ask for a CAN housing appointment and mention the provider by name** during the 211 assessment (e.g. Leeway).
- **Who-it's-for restrictions matter:** e.g. New Reach shelters serve women and women with children only, so the chatbot must not suggest them to a single man.
- **Resources restricted to a health condition** (e.g. Liberty: mental illness, addiction or HIV/AIDS): the chatbot should **not** ask people about health conditions. Instead it shows these resources with a clear label (e.g. "for people living with mental illness, addiction or HIV/AIDS") and lets the person decide whether it applies. If someone volunteers this information, the chatbot can use it to rank, but it never asks.

- **Referral-only resources can still be shown** when the referral route is something the person can act on. Youth Continuum (requires a DCF referral) is shown to young people with "Ask your DCF caseworker about a referral," or 211's youth pathway if they have no caseworker. Contrast: Yale Housing Clinic is Directory only because there's no route a resident can act on.

- **Safety comes before ranking.** If someone mentions abuse, domestic violence or feeling unsafe at home, the chatbot shows the BHcare/Umbrella Center 24/7 crisis hotline ((203) 736-9944, (203) 789-8104, toll-free 1-888-774-2900) first, before any other resource and regardless of score. Confidential shelter addresses are never stored or shown.

## Open questions

- Should resource type be part of ranking (direct support above referral)? Raised when SLS (8/9) outscored NHLAA (6/9).
- **Rethink the rubric for multi-service organizations.** One organization can have services with very different capacity and access (e.g. BHcare: a 24/7 DV hotline vs. supportive housing that needs a 211 referral). One score per organization blurs this. Likely fix: rate each program separately once organizations are split into programs for the chatbot resource file.
