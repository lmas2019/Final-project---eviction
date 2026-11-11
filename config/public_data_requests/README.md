# Public download recipes

These JSON files preserve URL manifests originally used with `scripts/acquire_indicator_leads.py`. They contain public source URLs, not credentials or downloaded datasets.

Example from the project root:

```powershell
.venv/Scripts/python.exe scripts/acquire_indicator_leads.py config/public_data_requests/lead_sources_round1.json
```

Downloads and provenance are written to the ignored `data/lead_acquisition/` folder. Recipes include failed/inaccessible leads as well as successful sources. A recipe is not proof a source is currently accessible or is a usable dataset. See the acquisition and 211 research reports for their status and reuse limitations. Other project acquisition scripts define their own source URLs.
