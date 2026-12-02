# Resource navigator (Part 2)

A resource page for New Haven residents. A person picks a situation or describes it, and the page points them to organizations from our reviewed resource list. Safety contacts always come first. A browsable directory lists every resource.

## Run it

```bash
cd resource-navigator
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 (chat page) or http://127.0.0.1:8000/directory.

## Update the resources

Edit `resource_review.xlsx`, then run `.venv/bin/python build_resources.py` to rebuild `data/resources.json`. The script prints a check report.

## Score the matcher

```bash
.venv/bin/python eval/run_eval.py                                   # original 49 test messages
.venv/bin/python eval/run_eval.py --cases eval/test_cases_holdout.csv   # 20 unseen messages
```

## Files

| Path | What it is |
|---|---|
| `app/matcher.py` | Keyword matcher: message → situation tags, safety alerts, clarifying question, details |
| `app/recommend.py` | Turns a match plus optional answers into what the page shows (ranking, filters, notes) |
| `app/main.py` | FastAPI server: `/api/chat`, `/api/resources`, and the two pages |
| `static/` | The chat page and directory (plain HTML, CSS, JS) |
| `data/` | Resources, word banks, matcher rules, safety contacts |
| `eval/` | Test messages, scoring script, saved results |
| `DESIGN_DECISIONS.md` | The rules the chatbot follows |
| `MY_DECISIONS.md` | Who decided what, for project reflections |

Messages are matched in memory and never stored.
