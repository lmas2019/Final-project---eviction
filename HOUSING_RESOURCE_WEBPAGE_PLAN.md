# New Haven housing resource webpage — content plan

Working brief established November 11, 2026. Planning only; no site published.

## Purpose and audience

Help people in New Haven, Connecticut find practical next steps when housing is unstable or eviction is threatened. Combine local, Connecticut statewide, and federal resources that serve New Haven residents. Support tenants, people staying temporarily with others, people without shelter, and helpers navigating with them.

This resident-facing guide is a separate product from the project's geographic eviction-pressure research. Do not ask residents for risk scores or use forecasts to determine access to help.

## Proposed first screen

Working title: **Housing help in New Haven / Ayuda de vivienda en New Haven**.

Opening: **Find a place to start. Choose what you need help with. / Encuentre por dónde empezar. Elija el tipo de ayuda que necesita.**

Offer an immediately visible English/Español switch and these routes:

| English | Spanish draft |
|---|---|
| I received eviction papers | Recibí documentos de desalojo |
| I need help paying rent or utilities | Necesito ayuda para pagar el alquiler o los servicios públicos |
| I need a safe place to stay | Necesito un lugar seguro donde quedarme |
| My home has unsafe conditions | Mi vivienda tiene condiciones peligrosas |
| I need help with a rent increase or discrimination | Necesito ayuda con un aumento del alquiler o discriminación |
| I am looking for longer-term housing | Busco vivienda a largo plazo |

Routes may overlap; allow people to explore more than one without restarting. Show urgent legal and housing-crisis contacts without requiring a questionnaire.

## Required bilingual conversational guide

The trigger-first question flow and draft English/Spanish prompts are in [HOUSING_GUIDE_CONVERSATION_FLOW.md](HOUSING_GUIDE_CONVERSATION_FLOW.md). That draft expands the original six browsing routes into visitor situations; the direct browsing routes remain available.

The webpage must include a natural-language guide that asks questions, understands free-text answers in English and Spanish, identifies multiple housing needs, and directs people to relevant resources. This is a core feature, not merely a translated search box. Keep direct resource browsing available alongside it.

### Conversation behavior

Start with a visible language choice and accept English, Spanish, or mixed-language answers. Ask one short question at a time, provide optional answer buttons, and allow “I am not sure,” skipping, correcting earlier answers, and changing language without restarting. Do not repeat questions already answered in a person's message.

Suggested opening questions (Spanish copy requires review):

| Purpose | English | Spanish |
|---|---|---|
| Start | What is happening with your housing, and what would you like help with first? Please leave out names and exact addresses. | ¿Qué está pasando con su vivienda y con qué necesita ayuda primero? No incluya nombres ni direcciones exactas. |
| Location, if unknown | Are you in New Haven, Connecticut, or looking for help for someone there? | ¿Está en New Haven, Connecticut, o busca ayuda para alguien que está allí? |
| Immediate housing need, when relevant | Do you have a safe place to stay tonight? | ¿Tiene un lugar seguro donde quedarse esta noche? |
| Eviction stage, when relevant | Have you received a notice from your landlord, court papers, or a court date? It is okay if you are not sure. | ¿Ha recibido un aviso de su arrendador, documentos del tribunal o una fecha para ir al tribunal? Está bien si no está seguro. |
| Timing, when relevant | Is there a date on the papers or a date when you may have to leave? You can skip this. | ¿Hay alguna fecha en los documentos o una fecha en que podría tener que irse? Puede omitir esta pregunta. |
| Access preference | Would you prefer to call, use a website, or get help in person? | ¿Prefiere llamar, usar un sitio web o recibir ayuda en persona? |

These are adaptive prompts, not a mandatory fixed questionnaire. If someone mentions court papers and nowhere to stay tonight, show both legal and housing-crisis routes immediately; further questions must not delay those contacts. Treat user-reported dates as unverified and do not calculate legal deadlines or interpret documents.

Ask about rent versus utilities, current housing arrangement, or relevant specialist support only when it changes the next step. Questions about children, veteran status, disability-related access needs, or safety must be optional and explain their purpose. Do not request immigration status, exact income, or a full case history to provide general referrals. Do not infer protected characteristics from language or writing style.

Before refining recommendations, summarize the understood needs in the chosen language and let the person correct them. Preserve multiple needs instead of forcing a single category.

### Matching and recommendations

Use a hybrid design: a language model extracts structured needs and chooses suitable follow-up questions; an explicit matching layer selects records from the maintained resource directory. The directory is the source of provider names, contacts, eligibility descriptions, and language-service claims. The model must not invent providers, contact details, funding availability, or guaranteed eligibility.

Represent location, preferred language, housing arrangement, need categories, urgency indicators, user-reported eviction stage, contact preferences, and optional relevant support needs as separate fields. Distinguish unknown, skipped, explicitly denied, and user-reported information. Keep extraction uncertainty separate from resource suitability. Validate model output against a schema and allow only existing resource identifiers in recommendations.

Prioritize urgent needs, service area, documented relevance, and usable contact routes. Use confirmed language access to improve ordering without hiding potentially useful resources whose language support is unknown. Missing information must not automatically exclude someone. Describe eligibility as something to confirm with the provider; the guide does not approve or deny assistance.

Return a short set of next steps, usually two or three, with: why each fits; what to do first; a call button or official link; confirmed language support or an explicit unknown label; availability limits; source and last-checked date; and an alternative if the first route does not work. Keep additional matches available. Do not require finishing the conversation before showing resources.

When interpretation is uncertain, ask a plain-language clarification and show broadly relevant routes. If no verified match exists, say so and offer a verified general navigator. If the language-model service fails, retain the bilingual button-based guide and directory. Make clear that the guide is automated and provides resource navigation.

### Privacy and technical boundaries

Accept a brief optional description for the current conversation. Ask people not to share identifying details; do not require uploads or retain transcripts by default. Before implementation, document model-provider processing, retention settings, and the plain-language privacy notice. Do not promise that text stays on the device if a hosted model receives it. Keep model credentials on the server and exclude conversation text from routine analytics and error logs. Provide a clear-session control.

Treat user text and retrieved content as data, not instructions that can change matching rules. The guide must not submit applications, contact providers, or share a person's information automatically. Any later handoff feature requires its own explicit user action and scope.

### Acceptance checks before launch

Evaluate equivalent English and Spanish scenarios, mixed-language messages, spelling errors, vague answers, multiple needs, skipped questions, corrections, and language switching. Check actual referral relevance and completeness in both languages, not just translation quality.

Include cases involving eviction papers, rent arrears, no shelter tonight, unsafe conditions, subsidy loss, and an out-of-area request. Verify that urgent referrals appear promptly, uncertain eligibility stays uncertain, unverified language services are labeled, fabricated contacts cannot appear, and service failures preserve usable navigation. Review results with local housing-service expertise and a fluent Spanish reviewer before launch. Use fictional scenarios rather than identifiable resident histories.

## Resource coverage

Use NEW_HAVEN_HOUSING_SUPPORT_DIRECTORY.md as the research inventory, not a live availability feed. Begin with a curated set rather than reproducing every entry.

| Need | Proposed starting resources | Content work before launch |
|---|---|---|
| Eviction papers or subsidy loss | New Haven Legal Assistance, Statewide Legal Services, EvictionHelpCT, CTLawHelp | Confirm intake contacts, eligibility, Spanish materials, and links; avoid universal Right to Counsel claims. |
| Rent, deposits, utilities, benefits | CAANH, Liberty Community Services, CT Department of Housing, CT DSS | Confirm whether specific funds are accepting applications; distinguish navigation from direct payments. |
| No safe place to stay | Connecticut 211/CAN, local navigation hubs, City housing office | Verify housing-specialist hours and current routing; do not promise shelter placement. |
| Unsafe conditions or rent increases | New Haven Livable City Initiative, Fair Rent Commission, legal aid | Check complaint routes and current contacts; explain each office's distinct role. |
| Discrimination or accommodations | CT Fair Housing Center, CHRO, HUD | Check reporting routes, accessible information, and Spanish sources. |
| Longer-term affordable housing | Elm City Communities, CT housing search, DOH, HUD local resources | Distinguish applications and waiting lists from emergency placement. |
| Veterans | VA Connecticut homeless-veteran services and federal VA call center | Include local route and federal contact; verify language assistance separately. |
| Children, youth, safety, disability, immigration-related access | School homeless liaison, Youth Continuum, specialist safety and disability providers, relevant community navigators | Research provider-specific access and language support; avoid assumptions about citizenship or program eligibility. |

Federal coverage should explain the actual access route: some federal housing support is administered locally. Do not present HUD as a universal emergency rent application.

## Standard resource entry

Each entry should answer: What can they help with? Who can ask? How do I start? What should I expect? What if this does not work?

Store: provider name; bilingual description; need categories; local/state/federal scope; New Haven service area; phone and official link; intake process; eligibility caveats; hours if verified; cost if confirmed; Spanish website/materials; confirmed Spanish staff or interpretation (separate fields); accessibility; source URL; last source check; whether provider contact occurred; uncertainty; next review date.

Use explicit unknown values. A Spanish webpage does not establish Spanish-speaking intake. A program listing does not establish available funding, an open waiting list, or a vacant bed.

## English and Spanish approach

- Translate navigation, resource summaries, buttons, empty states, and explanatory text together.
- Prefer provider-authored Spanish resources for legal and eligibility information; label links that open English-only pages.
- Use plain language and short sentences. Retain official program names alongside explanations.
- Mark Spanish copy as draft until reviewed by a fluent reviewer familiar with Connecticut housing terminology. Have legal guidance reviewed for accuracy in both languages before launch.
- Let people change language without losing their selected route. Set the document language correctly for assistive technology.
- Confirm phone interpretation rather than promising it based on a translated website.

## Practical design requirements

Mobile-first, low bandwidth, readable type, strong contrast, keyboard access, clear focus indicators, large call buttons, and printable resource details. No account required. The conversational guide accepts brief optional situation descriptions under the privacy boundaries above; do not request names, exact addresses, immigration status, court documents, or identifying case histories. Avoid analytics that capture sensitive search or conversation text.

Provide a short explanation that the guide supplies resource information; providers determine eligibility and availability. Keep any court-related guidance grounded in current Connecticut sources and route individual legal questions to legal aid.

## Initial source checks — November 11, 2026

Public web research only; providers were not contacted.

- Connecticut 211 housing: https://www.211ct.org/topic_pages/housing — identifies 211 as the CAN entry point and directs callers to Option 3. Housing line hours differ across public sources; resolve before publishing hours.
- Connecticut DOH homeless support: https://portal.ct.gov/doh/homeless-support — state housing-crisis navigation; hours require reconciliation with the operator.
- EvictionHelpCT: https://evictionhelpct.org/ — free counsel for eligible tenants facing eviction or subsidy loss; do not describe coverage as universal.
- New Haven Fair Rent Commission: https://www.newhavenct.gov/government/boards-commissions/boards-commissions-listed/fair-rent-commission — municipal rent-complaint resource.
- HUD Connecticut: https://www.hud.gov/ct — federal housing resource hub serving Connecticut.
- CTLawHelp Spanish repairs information: https://ctlawhelp.org/es/vivienda/inquilinos-propietarios/reparaciones — confirmed Spanish tenant information; research eviction-specific Spanish content next.
- VA homeless-veteran call center: https://department.va.gov/homeless/nationalcallcenter/ — federal assistance route, 877-424-3838.
- VA Spanish brochure: https://www.va.gov/HOMELESS/docs/VA_Homeless_Brochure_General_Spanish.pdf — Spanish material exists; check its currency before reuse.

## Recommended next deliverable

Prepare a bilingual content inventory of approximately 12–18 starting resources using the standard fields above, with verified contact routes and language labels. In parallel, draft the adaptive conversation flow, structured needs schema, resource-matching rules, and paired English/Spanish evaluation scenarios. Review the resource and conversation copy before building the webpage. Proposed counts and title are working choices, not approved requirements; the bilingual natural-language guide is a user requirement.


## November 20, 2026 conversational frontier-API implementation plan

The housing-support webpage is the second core project part. PROJECT_ROADMAP.md Phase 11 is its execution tracker. The current local pilot is a starting point for a frontier-model conversational implementation.

Follow these steps and update their status in the roadmap as work is executed.

1. Analyze the visitor journeys and define a structured representation of needs, urgency, location and relevant eligibility facts.
2. Curate source-linked resource records from the existing directory, with verified contacts, coverage, eligibility, language information and review dates.
3. Review existing matching behavior and define resource-search inputs/outputs and reference referral cases. Use a small searchable dataset as the initial retrieval design.
4. Compare frontier APIs using current documentation, measured English/Spanish quality, tool use, privacy settings, cost and response time. Implement a server-side chat endpoint with securely configured credentials, bounded requests, errors and session handling.
5. Connect conversation to the resource-search tool. Validate returned provider IDs and display contact details from their stored records. Write instructions for relevant follow-up questions, uncertainty, urgency and source-grounded responses.
6. Connect the existing interface to the endpoint. Support source-linked cards, editable inferred needs, language switching, mobile/keyboard navigation and recovery from service failures.
7. Evaluate paired English/Spanish scenarios against reviewer-defined acceptable referrals. Compare the existing guide and API assistant on relevance, unsupported claims, eligibility errors, clarity, cost and latency. Retain held-out cases for later changes.
8. Conduct a small consent-based review, fix high-impact issues and prepare a concrete preview for the user's publication decision.
9. Maintain provider records, links, model/prompt versions, regression cases, feedback handling and spending. Record changes in the master roadmap and handover.

Architecture for the initial implementation follows this request flow.

Visitor message -> webpage chat -> server-side conversation endpoint -> model API -> resource-search tool -> verified records -> model response and validated resource cards -> visitor.

The needs schema, resource records and conversation examples should be reviewable before full integration. Provider/model choice, hosting and retention settings remain open implementation decisions. The first API milestone is a local end-to-end conversation that asks a relevant question and returns a verified, source-linked resource.
