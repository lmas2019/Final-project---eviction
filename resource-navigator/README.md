# Resource navigator (Part 2)

**Full write-up: [REPORT.md](REPORT.md)** (methods, results, discussion).

A resource page for New Haven residents. A person picks a situation or describes it, and the page points them to organizations from our reviewed resource list. Safety contacts always come first. A browsable directory lists every resource.

## Run it

```bash
cd resource-navigator
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 (chat page) or http://127.0.0.1:8000/directory.

### Optional: AI matching (free)

Without this, the page matches messages with keywords. To use the AI matcher:

1. Create a free account at https://console.groq.com, turn on zero data retention under Data Controls, and create an API key.
2. Create `resource-navigator/.env` containing `GROQ_API_KEY=your-key` (this file is never committed).
3. Restart the server. Results show "Matched using AI" at the bottom; if the AI is unavailable, the page falls back to keywords.

The free plan allows about 4 messages a minute and has a daily cap, so avoid long test runs before a demo.

## Update the resources

Edit `resource_review.xlsx`, then run `.venv/bin/python build_resources.py` to rebuild `data/resources.json`. The script prints a check report.

## Score the matcher

```bash
.venv/bin/python eval/run_eval.py                                   # original 49 test messages
.venv/bin/python eval/run_eval.py --cases eval/test_cases_holdout.csv   # 20 unseen messages
.venv/bin/python eval/run_eval.py --matcher ai      # AI matcher (needs the Groq key; slow on the free plan)
```

## Files

| Path | What it is |
|---|---|
| `app/matcher.py` | Keyword matcher: message → situation tags, safety alerts, clarifying question, details |
| `app/llm_matcher.py` | AI matcher (open-source model on Groq's free plan), with the keyword matcher as safety net and fallback |
| `app/recommend.py` | Turns a match plus optional answers into what the page shows (ranking, filters, notes) |
| `app/main.py` | FastAPI server: `/api/chat`, `/api/resources`, and the two pages |
| `static/` | The chat page and directory (plain HTML, CSS, JS) |
| `data/` | Resources, word banks, matcher rules, safety contacts |
| `eval/` | Test messages, scoring script, saved results |
| `DESIGN_DECISIONS.md` | The rules the chatbot follows |

This app never stores messages. With the AI matcher on, each message is sent to Groq to be classified.
