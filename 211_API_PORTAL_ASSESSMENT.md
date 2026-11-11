# 211 National Data Platform portal assessment

Checked November 10, 2026 at the user's request: https://apiportal.211.org/.

## Finding

The portal is real and may be useful for the provider directory. Its publicly advertised Search, Export and Query APIs describe **organizations, services and service locations**, rather than a documented public historical series of assistance requests. The word “contacts” in a resource-directory query must not be assumed to mean caller interactions.

This is **not a finding that call/needs data cannot be accessed through any NDP arrangement**. Official documentation says some contributing 211 organizations can upload contact/needs data and share access with authorized third parties. Connecticut's participation, available categories/history, aggregate export method and external access have not been confirmed. No numeric requests acquired, account created, subscription accepted, API key configured or external inquiry sent.

## What is documented

| Product or route | Advertised scope | Project relevance |
|---|---|---|
| Search V2 | Find resources using keywords/taxonomy and filters | Could improve the housing-support organization directory if CT coverage and permission are confirmed. |
| Export V2 | Bulk resource records and service locations | Provider inventory, not proof of historical demand data. |
| Query V2 | Detailed service/location/resource queries | Potential structured provider metadata. No public needs-history endpoint verified. |
| Developer trial | Limited API/data access for development | Useful for testing eligible products, not assurance that CT demand history is included. |
| Contributed contact/needs data | Available to some contributors and authorized third parties through NDP arrangements | Potential route to the desired data, but requires confirmation and local-source authorization. |
| Explore reports | Organization-admin-restricted resource/API usage dashboards | “API requests” here must not be confused with residents' requests for assistance. |

The public `/apis` page did not expose operation schemas through the text tool, so no endpoint schema was independently verified. Do not invent an endpoint or build an authenticated client against a guessed route.

## Concrete next access question

Add this to the existing unsent aggregate request:

> Does United Way of Connecticut contribute historical caller needs/contact data to the 211 National Data Platform? If so, is there an API product or aggregate export available to an external student research project for monthly New Haven/ZIP-level rent, utility and housing-help requests? We need counts by observation month and category, not the resource/service directory or technical API-usage statistics. Could you identify the product/endpoint documentation, covered dates/geographies, access approval process and any fees? We only need privacy-preserving aggregate data.

A developer trial key alone does not establish permission or coverage for the desired data. If access is granted, obtain the exact product/operation schema and permitted aggregate fields before configuring a local client. Keep credentials out of chat and source control. Do not seek individual caller records.

## Sources

- [Portal API descriptions](https://apiportal.211.org/)
- [Official FAQ: contributed data, trials and partner access](https://register.211.org/Home/FAQs)
- [Official analysis documentation: resource/contact data and authorization](https://register.211.org/Home/AnalyzeData)
- [Explore report restrictions](https://apiportal.211.org/explore)
- [Public API listing](https://apiportal.211.org/apis)

The request-history acquisition remains open. Public report exports from ct.211counts.org remain a separate viable route through the user-accessible dashboard.


## Actual Export V2 definition inspected - November 11, 2026

User supplied Downloads/ExportV2.json. Original copied unchanged to data/lead_acquisition/211_export_v2_openapi.json; hash and operation review saved in output/acquired_leads/211_export_v2_schema_review.json. The schema confirms directory-only operations here, not request history. Useful fields include organization legal status; service taxonomy, eligibility, application process, required documents, fees, languages and service areas; location accessibility/transport; and last-updated/verified dates. Nullable text waitTime is not live capacity.

Next exact operation: GET https://api.211.org/resources/v2/export/filters/data-owners. Use the portal's authorized subscription; authentication scheme is Api-Key header (query key also supported, but header avoids URL logging). No key obtained/configured or API request sent. Identify Connecticut's real owner code from returned list, then discover service-area locality values for that owner before bulk export. Service areas represent whom a service covers; physical location filtering alone can miss regional/statewide providers. Bulk operation is GET /organizations with required dataOwners, includeInactive, skip and size (1?1000). No owner code or accessible CT coverage assumed. Response description mentions countAvailable but schema declares an array, so inspect an actual permitted response before implementing pagination. Illustrative example records must not be imported as real organizations.
