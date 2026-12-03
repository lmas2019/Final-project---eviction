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
- **Lead with the most direct source of help.** Government resources (e.g. DSS, DMHAS/CMHC) are shown in the chatbot, but the chatbot's advice leads people to the most direct source of help first (e.g. CAANH's energy line for a utility shutoff), with the government resource after it. This supports ranking Direct support above Referral / navigation (see open question).
- **Resource type** column: Direct support, Referral / navigation, or Information / self-help.
- **Show in** column: "Chatbot + directory" or "Directory only". Directory-only resources appear in the website's browseable directory but are never suggested by the chatbot (e.g. Yale Housing Clinic: no way for residents to contact it).
- **Service area** is tracked per resource (towns or ZIPs) so the chatbot can ask for a town/ZIP and check eligibility (e.g. NHLAA's 22 towns, EvictionHelpCT's four ZIPs).
- **Shelter goes through 211.** Most New Haven shelters (Columbus House, New Reach, CCA so far) require people to contact 211 first for a CAN assessment and referral/placement. For shelter needs, the chatbot should lead with 211 rather than individual shelter phone numbers, and can mention the providers 211 may connect them to. Where a provider says to, the chatbot can tell people to **ask for a CAN housing appointment and mention the provider by name** during the 211 assessment (e.g. Leeway).
- **Who-it's-for restrictions matter:** e.g. New Reach shelters serve women and women with children only, so the chatbot must not suggest them to a single man.
- **Resources restricted to a health condition** (e.g. Liberty: mental illness, addiction or HIV/AIDS): the chatbot should **not** ask people about health conditions. Instead it shows these resources with a clear label (e.g. "for people living with mental illness, addiction or HIV/AIDS") and lets the person decide whether it applies. If someone volunteers this information, the chatbot can use it to rank, but it never asks.

- **Referral-only resources can still be shown** when the referral route is something the person can act on. Youth Continuum (requires a DCF referral) is shown to young people with "Ask your DCF caseworker about a referral," or 211's youth pathway if they have no caseworker. Contrast: Yale Housing Clinic is Directory only because there's no route a resident can act on.

- **Safety comes before ranking.** If someone mentions abuse, domestic violence or feeling unsafe at home, the chatbot shows the BHcare/Umbrella Center 24/7 crisis hotline ((203) 736-9944, (203) 789-8104, toll-free 1-888-774-2900) first, before any other resource and regardless of score. Confidential shelter addresses are never stored or shown.

- **Seasonal resources need dates.** Some services only run part of the year (e.g. Upon This Rock's warming center: walk-in, no referral, 7pm-7am, Nov 22, 2026 to April 2027). The resource file should store start/end dates and hours so the chatbot only shows them in season. This matters because a walk-in warming center is one of the few ways to get a bed tonight without going through 211.
- **211's housing specialists only work weekdays.** Per DOH, the 211 Housing Crisis Specialist line (option 3) is Mon-Fri 8:30 am-4 pm. On evenings and weekends, the chatbot should not only say "call 211": it should also show the warming centers open that night (walk-in, 7 PM-7 AM) and any 24/7 lines (e.g. BHcare DV hotline). To confirm: whether 211's general line can help with shelter after hours.
- **Warming centers (2026-27)** come from the GNH CAN flyer (updated 11/3/2026; refreshed at https://uwgnh.org/can-resources) and live on the "Warming centers 2026-27" tab: 7 walk-in sites (3 in New Haven, plus Hamden, West Haven, Milford, Shelton), each with its own dates, hours and rules. When someone needs somewhere to stay tonight, the chatbot shows the sites open on that date, nearest/New Haven first, with hours, line-up time and "call ahead to check capacity." The list should be refreshed when CAN publishes updates.
- **Always show 988 for suicide-related crises.** If someone mentions suicide, wanting to hurt themselves, or a mental health crisis, the chatbot shows the 988 Suicide & Crisis Lifeline (call or text 988, free, 24/7) first, before anything else and regardless of ranking. Same priority as the domestic violence hotline rule.
- **Unaccompanied minors (under 18)** are never sent to warming centers (all are 18+). The chatbot tells them to call 211, which has a protocol to connect minors to Runaway & Homeless Youth providers with youth shelter beds.

- **Journey phases.** Resources are tagged with where they help in a person's housing journey: **Facing loss** (eviction/foreclosure threatened or filed) → **Immediate support** (unhoused, needs a safe place or basic needs now) → **Recovering** (stabilizing, rebuilding, planning future housing). Not everyone's journey follows this order, and a resource can fit several phases. This is how homeowner/homebuyer resources (NHS, Habitat, CHFA, homebuyer classes) are in scope: foreclosure help fits "Facing loss," and homebuying education fits "Recovering." The chatbot works out the person's phase from what they say and shows resources for that phase first.
- **Match resources to the person's timeframe.** Some resources are for planning ahead, not crisis help (e.g. NeighborWorks New Horizons: affordable housing with waitlists of up to 3 years, renter-readiness and homebuyer classes). They're best for people who already have a short-term solution in place. The chatbot should show them when someone is planning ahead (or after crisis resources), not as the answer to "I need somewhere to stay tonight." The directory's 1-6 stages may help here.

- **Added from the CT Tenants Union resources list (Nov 30):** Weatherization Assistance Program (#45) and CTLawHelp.org (#46); the Right to Counsel hotline (1-800-559-1565) added to EvictionHelpCT (#3).

- **Cover every situation, not just homelessness.** While reviewing, it's easy to focus on immediate homelessness support. The chatbot also needs answers for the earlier situations in the mockup (repairs/unsafe conditions, rent increases, utility shutoffs, discrimination). Before removing a resource, check whether it's the main option for one of those situations. Example: Livable City Initiative (#33) is kept and shown only for repair/unsafe-condition problems, with a note that a complaint can lead to an inspection but won't provide money or stop an eviction.

- **Some resources need monitoring.** Waiting lists, application windows, class dates and warming-center seasons change. The sheet's "Monitor (what changes)" column records what to watch and where announcements appear (e.g. Elm City Communities' Section 8 list, closed since May 1, 2026). The chatbot resource file should store a status (open/closed) and a "last checked" date for these, and say plainly when something is closed (e.g. "The Section 8 waiting list is closed right now. Here's how to find out when it reopens") rather than hiding it.

- **Finding: few options pay back rent for New Haven renters.** A 211 search for rental/rent payment assistance centered on New Haven (Nov 30, 2026) returned no New Haven program. The nearest were town-restricted programs in other towns (Hamden, 1.3 miles away, Hamden renters only; the Valley towns) plus the VA SSVF line for veterans. CAANH and the Eviction Prevention Fund did not appear. EPF (#44) is marked unverified and hidden from the chatbot. For "I'm behind on rent," the chatbot should be honest that direct rent money is limited, point to CAANH case management (#6), legal help (NHLAA, EvictionHelpCT) and 211, and not promise funds. Worth noting in the final report as a gap.

## Chatbot plan (Dec 1, 2026)

- **English first.** Spanish (button labels, keywords, cards) comes after the first working version.
- **Separate from Part 1 for now.** The resource page doesn't link to the eviction-pressure model yet; we may merge later.
- **Situation tags** are drafted by Claude in the sheet (column T, "Situation tags (DRAFT)") for review. The vocabulary is on the "Tags guide" tab and follows the mockup's buttons, plus "Food and basic needs," "Homeowners," "Abuse or feeling unsafe" and "Mental health or substance use" (used only if the person mentions it; never asked).
- **Follow-up questions** (all optional, skippable): household (just me / with children), gender, age range, veteran. They're used only to drop resources a person clearly can't use (e.g. a women-only shelter); an unknown answer never hides anything. Eligibility is drafted in columns U-Y (Household, Gender, Ages, Veterans only, Limited to).
- **Follow-up answer options (agreed):** age range Under 18 / 18-24 / 25-61 / 62+ (18-24 because several youth programs use it); gender Woman / Man / Another identity / Prefer not to say (only "woman" or "man" filters anything); household Just me / Me and my children.
- **Skipped questions mean limits must be visible.** Because every question is skippable, each resource card always shows its limits (e.g. "Women and women with children only," "Veterans only," "Ages 18-24") so people can judge for themselves.
- **Food resources stay in the chatbot.** People facing housing insecurity often also need food, so "Food and basic needs" resources are shown in the chatbot.
- **Warming centers and families.** The CAN flyer lists warming centers as "Individuals 18+" without saying whether children with a parent can come. For someone with children, the chatbot still shows the warming centers open tonight, with "Call the site to confirm whether children are allowed," and leads with 211 for family shelter (e.g. CCA, New Reach). Unaccompanied minors still go to 211, never to warming centers.
- **Rows not yet reviewed are shown with a "not yet verified" tag** (user decision, Dec 1) rather than held back. `build_resources.py` sets `verified: false` for any row whose notes say NOT YET REVIEWED, Not yet fully reviewed, USER TO SPOT-CHECK or UNVERIFIED.
- **Resource file:** `build_resources.py` turns the sheet into `data/resources.json`. It never copies Additional notes, removes staff emails from contacts (role inboxes like info@ are kept), splits CAANH, Cornell Scott, The Connection and DOH into programs (program scores are inherited from the organization until rated separately), and adds each warming center as its own seasonal entry. CAN (#43) is directory-only in the file because the chatbot shows it on the 211 card.
- **"Applications closed" is not "shut down."** When a waiting list or application window is closed, the resource is marked `applications_closed` (never just "closed"), and the card says plainly what is closed and that the organization is still operating (e.g. Habitat: homeownership applications closed, join the email list; Elm City Communities: Section 8 list closed, ask about public housing).

## Keyword matcher (Dec 1, 2026)

- **Word list:** written by Marley; saved unchanged as `data/keyword_bank.json`.
- **Crisis phrases** (suicide, self-harm) go on their own list that shows 988 first, ahead of everything, the same as the domestic violence rule.
- **Ambiguous safety phrases ask a clarifying question** instead of guessing. For example, "I don't feel safe" leads to: "Are you worried about your physical safety, or are your apartment conditions unsafe or unlivable?" The answer branches to the DV hotline or to repairs. The 24/7 DV hotline is shown in small print under the question, so someone in danger sees it even if they don't answer.
- **Before asking, check the rest of the message.** If an unclear "unsafe" phrase appears, the matcher first looks for words that settle it: a clear abuse word or a relationship word (partner, boyfriend, husband...) goes straight to the DV hotline; a repairs word goes to repairs, with the DV hotline still in small print. Only if nothing settles it does the chatbot ask.
- **Domestic violence contacts** (in `data/safety_contacts.json`): CT Safe Connect first ((888) 774-2900, ctsafeconnect.org; statewide and connects to the local center, BHcare in New Haven), then the National Domestic Violence Hotline (1-800-799-7233). BHcare stays a resource card.
- **Spanish is paused for the keyword version.** The Spanish lists stay in the word bank file but aren't used. Spanish comes back with the Spanish version of the page.
- **Word bank v2** (`data/keyword_bank_v2.json`, written by Marley): strong keywords, weak keywords (only count with a second signal for the same tag; never raise the DV alert alone), phrases, Spanish lists and a "Helping someone else" list. Changes for the safety rules (crisis, overdose, unclear safety, stress, and a few removals) are in `data/matcher_rules_v2.json`, with a reason for each.
- **Partial matching uses topic pieces only** (decision Dec 1): a shorter piece of a phrase only counts if it has 2 topic words; words that frame a question (how, where, what, who, find, apply, know, looking) don't count. Tested against partial matching on and off; see `eval/results/`.
- **"apartment," "housing," "rent" and "help me" are weak keywords** (in `matcher_rules_v2.json`), because on their own they tagged almost any message.
- **Only a whole keyword or phrase raises the DV alert.** Weak words or a partial piece of an abuse phrase lead to the clarifying question instead (found by the unseen test set: "It doesn't feel safe living here" was raising the alert).
- **Unseen test set** (`eval/test_cases_holdout.csv`, 20 messages) was written after word bank v2 and before scoring, and not changed after seeing results. It's the fairer measure for the report.
- **Everyday stress words** ("stressed out," "can't cope") don't count as mentioning a health condition. They add general mental health support (open to anyone) at the end of the results, never resources limited to people with a condition.
- **Exact phrases first, then sub-phrases.** If no exact phrase matches, the matcher tries shorter pieces of each phrase, e.g. "notice to quit" inside "got a notice to quit."

## The page (Dec 1, 2026; proposed by Claude, for review)

- **Age ranges are Under 18 / 18-24 / 25-59 / 60 or older** (Dec 1; changed from 25-61 / 62+ so 60-year-olds count as older adults, e.g. for the Agency on Aging). Programs with exact age rules (e.g. Whalley Terrace 62+, renter's rebate 65+) show their own ages on the card.
- **The questions can be skipped with one button**, which hides them and clears any answers; a link brings them back.
- **The situation buttons are headed "I need help with..."**
- **Results open in a full-screen panel** over the page (Marley chose this over a new window; a new window risks pop-up blockers and lost tabs on phones). It closes with an X, "Back to search" or Esc, and repeats the 911 / 988 / DV line at the top. After a search, changing an optional answer shows a "See updated results" button rather than reopening the panel on every click.
- **The follow-up questions sit at the top of the page** as an optional "Tell us more about your situation" panel (Marley's change: originally under the results). They can be answered before or after searching; changing an answer updates any results showing. Nothing is required, so quick questions still get an answer right away.
- **Programs made for a group the person said they're in come first** (after 211 for shelter), e.g. the VA's homeless-veteran program for someone who said they're a veteran (Dec 3, found when Marley tested as a veteran and the VA program was 5th).
- **Ranking order:** fit to the person's situations → programs open to anyone before programs limited to a group the person hasn't said they're in (e.g. Liberty, VA, IRIS) → open applications before closed → direct help before referral before information → accessibility score. 211 is pinned first for "a safe place to stay."
- **"New Haven tenants/residents" labels don't count as a limit** for ranking, since everyone using the tool is in New Haven.
- **Under 18: veterans-only programs are dropped**, along with warming centers and adults-only programs.
- **"Start here" = the top 3 results**; the rest are under "Other options" (4 shown, more behind "Show more").
- **A red safety bar on every page** lists 911, 988 and CT Safe Connect.
- **When nothing matches**, the page says so and suggests picking a situation or calling 211.


## AI matcher (Dec 2-3, 2026)

- **Free and hosted: Groq's free plan** running an open-source model (default `openai/gpt-oss-20b`, set by `GROQ_MODEL`). Chosen because the project has no budget and the demo will be a video. Paid APIs were ruled out on cost; Google Gemini's free tier was ruled out because its terms let Google use and read messages, forbid sensitive information and require users to be 18+; a local model (Ollama) was ruled out to avoid a 5 GB download.
- **The AI only classifies** into the same tags, safety flags and details as the keyword matcher (a fixed JSON format). It never writes advice; resources still come only from the reviewed list. The message is treated as data, so instructions inside it are ignored.
- **Keywords stay as a safety net:** the keyword matcher always runs too, and either one can raise a safety alert. The AI decides whether "unsafe" is still unclear, since it reads context. If the AI fails, times out or has no key, the keyword result is used.
- **Privacy:** messages go to Groq only when the key is set; Groq doesn't keep API messages by default, and zero data retention should be turned on in Groq's settings. The page's privacy note changes automatically to say so and asks people to leave out names and addresses. This app still stores nothing.
- **The key lives in `resource-navigator/.env`**, which is never committed.
- **The results panel says "Matched using AI" or "Matched using keywords"**, so testers (and people using it) can tell which was used.
- **Results (Dec 3):** fully correct on 84% of the original 49 test messages (keywords: 67%) and 95% of the 20 unseen messages (keywords: 55%). It caught indirect crisis language and paraphrases that keywords missed. Its safety mistakes were all over-cautious (the DV alert shown three times where we expected the clarifying question or only the youth line); it missed no crisis or abuse case. The instructions were written after seeing the original 49, so the unseen score is the fairer one. Saved in `eval/results/`.
- **Free-plan limits shape testing:** about 8,000 tokens a minute (around 4 messages) plus a daily cap. Repeated full test runs used up the daily allowance on Dec 2, so plan test runs and avoid heavy testing before recording the demo.

## Open questions

- **Neighboring-town programs:** should the chatbot include town-restricted programs for people who live just outside New Haven (e.g. Hamden Rental Assistance, 11 Pine St, 203-562-5129, Hamden renters only)? Only works if the chatbot asks for the person's town.

- **CT Legal Services (ctlegal.org, 860-344-0447):** on hold until we confirm whether it takes New Haven cases. NHLAA covers the New Haven area, so CLS may only send people back there.

- Should resource type be part of ranking (direct support above referral)? Raised when SLS (8/9) outscored NHLAA (6/9).
- **Rethink the rubric for multi-service organizations.** One organization can have services with very different capacity and access (e.g. BHcare: a 24/7 DV hotline vs. supportive housing that needs a 211 referral). One score per organization blurs this. Likely fix: rate each program separately once organizations are split into programs for the chatbot resource file.
