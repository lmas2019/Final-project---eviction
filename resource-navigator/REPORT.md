# New Haven Housing Help: a resource chatbot that only points to verified help

**Part 2 of "Predicting eviction-filing pressure in New Haven and enhancing access to support"** (CPSC 1710, Fall 2026).
Part 1, the eviction-pressure model, is described separately.

- **Code:** [`resource-navigator/`](.) in this repository ([setup](#5-reproducing-the-project))
- **Demo video:** [link to come]
- **Status:** working prototype, run locally; not an official service

![The chat page](docs/screenshots/start-page.png)

## Summary

People facing eviction, a shutoff or a night without a place to stay in New Haven have dozens of organizations to choose from, each with its own rules, contacts and waiting lists. We built a web page where a person picks a situation or describes it in their own words, and gets a short, ranked list of local organizations that fit, starting with the most direct source of help.

The page never makes up recommendations. Every result comes from a database of 46 resources that we reviewed by hand. Messages are matched to situations two ways: keyword lists, and a free open-source AI model that only sorts each message into the same fixed categories. On 20 test messages written after the system was built, the AI matched **95%** fully correctly, against **55%** for our best keyword lists, and it caught indirect crisis language that keywords missed. Safety contacts (988, domestic violence lines, 911, and 211 for anyone under 18) always come first.

## 1. Introduction

### The problem

Help exists in New Haven, but finding the right door is hard:

- The directory we started from lists **43 organizations** across legal help, shelter, rental assistance, utilities and more. Each has its own eligibility rules and way in.
- **Most shelters only accept people referred through 211**, and 211's housing specialists work weekdays from 8:30 am to 4 pm. On evenings and weekends, walk-in warming centers may be the only way to get somewhere warm without a referral.
- **Waiting lists open and close.** The Section 8 list run by Elm City Communities has been closed since May 1, 2026; Habitat for Humanity's homeownership applications were closed when we checked.
- **Some help is thinner than it looks.** A 211 search centered on New Haven (Nov 30, 2026) returned no program paying back rent for New Haven renters.

General search tools don't solve this. A 211 search for "housing" near ZIP 06511 returns 536 results, the first a group home 23.7 miles away. A general-purpose chatbot can sound confident while inventing a program or a phone number, which is a real risk for someone in crisis.

### Our goal

A page that:

1. **Only suggests resources from a list we verified**, never anything generated.
2. **Understands everyday descriptions** ("the bank says they're going to auction my house"), not just exact keywords.
3. **Puts safety first:** crisis, overdose, domestic violence and under-18 contacts before anything else.
4. **Is honest about gaps:** for example, says plainly when a waiting list is closed or when direct rent money is limited.
5. **Protects privacy:** stores nothing people type.

## 2. Methods

### 2.1 Building and verifying the resource database

We started from a directory of New Haven housing resources and checked each entry by hand against the organization's own website: who it serves, how to reach it, what it actually provides, hours, languages, and whether anything was closed or seasonal. Phone numbers and processes were confirmed where possible; contacts that only reach a named staff member were noted for recheck.

- **46 resources** reviewed (40 checked against their websites so far; 6 are marked "not yet verified" on the page).
- **2 removed** because they don't serve people directly (one supplies linens to shelters).
- **Multi-program organizations split into programs**, each with its own contact: for example, Community Action Agency of New Haven's energy assistance, rental case management and transitional services.
- **7 walk-in warming centers** for the 2026-27 season added from the Greater New Haven Coordinated Access Network's flyer, each with its own dates, hours and entry rules, so the page shows only the ones open tonight.

The review lives in a spreadsheet (`resource_review.xlsx`). A script (`build_resources.py`) turns it into the file the page reads (`data/resources.json`: 63 entries, 57 shown by the chatbot and 6 in the browsable directory only). It leaves out internal notes, removes named staff emails, and prints a check report (resources with no tags, no contact, no score, or not yet verified).

### 2.2 Ranking and tagging

**Accessibility score (3-9).** Each resource is rated 1-3 on three factors:

| Factor | 3 | 2 | 1 |
|---|---|---|---|
| Direct access | Call or walk in yourself | Online form, or a callback after screening | Needs a referral (211, a caseworker, a clinician) |
| Capacity | Help is readily available, or a referral line where capacity isn't a limit | Not stated (the usual case) or some limits | Heavily constrained, or the waiting list is closed |
| Clear next step | A self-service step that starts access to the provider's own services | Contact info that only informs or refers elsewhere | No contact info |

The score is only used to order resources that already fit. **Nothing is hidden because of a low score.**

**Tags.** Each resource has:

- **Situation tags** from a fixed list of 13 (rent or move-in costs, eviction or landlord pressure, a safe place to stay, repairs, rent increase, utilities, finding housing, discrimination, understanding my options, food and basic needs, homeowners, abuse or feeling unsafe, mental health or substance use).
- **Who it's for:** household (families only?), gender, ages, veterans only, and a short "who it's for" label shown on every card.
- **Status:** "applications closed right now" (never implying the organization has shut down), seasonal dates, and "not yet verified."

**Ranking order** for resources matching a person's situation:

1. 211 first for "a safe place to stay," since most shelters require it.
2. Programs made for a group the person said they're in (e.g. veterans' programs for a veteran).
3. How many of the person's situations the resource covers.
4. Open to anyone before programs limited to a group.
5. Open applications before closed ones.
6. Direct help before referral services before information-only sites.
7. Accessibility score.

### 2.3 Conversation design and safety rules

- **Optional questions, never required:** who needs help (just me or with children), gender, age range (under 18, 18-24, 25-59, 60+) and veteran status. They only remove places a person clearly can't use (for example, a women-only shelter for a man). Anything unanswered hides nothing, and every card states who it's for.
- **Never ask about health conditions.** Programs limited to people with a condition are labeled ("for people living with HIV/AIDS") so people can decide for themselves.
- **Safety first:**
  - Suicidal thoughts or crisis: **988** before anything else.
  - Overdose: **911**, then 988.
  - Domestic violence: **CT Safe Connect (888) 774-2900**, then the National Domestic Violence Hotline.
  - Under 18: **211's youth line**; never adult warming centers.
- **Clarifying question for ambiguous "unsafe."** "I don't feel safe here" could mean danger from a person or a dangerous building. If nothing else in the message settles it, the page asks which, with the domestic violence lines in small print underneath.
- **Honest notes:** for example, "Direct help paying back rent is limited in New Haven right now," and, after 4 pm or on weekends, that 211's housing specialists are closed and which warming centers are open tonight.

### 2.4 Keyword matching (step 1)

The first matcher maps a message to situation tags with word lists written for this project:

- **Word list v1:** 426 phrases across 13 situations.
- **Word list v2:** strong keywords (785), weak keywords that only count alongside another signal (174) and phrases in several tenses (1,057). Spanish lists were also written but are switched off for now.
- **Matching rules:** whole words only, a `*` wildcard for word endings, and "partial" matching that accepts a shorter piece of a long phrase if it has at least two topic words (so "notice to quit" matches inside "I received a notice to quit," but "how do I apply for" does not count on its own).
- **Safety rules layered on top:** suicide and self-harm phrases moved to a crisis list; ambiguous "unsafe" phrases moved to the clarifying question; everyday stress words ("stressed out," "can't cope") add general support at the end of the results rather than counting as a mental health condition. Only a whole keyword or phrase can raise the domestic violence alert.

### 2.5 AI matching (step 2)

The second matcher sends the message to **`gpt-oss-20b`**, an open-source model, hosted on **Groq's free plan**. The model is instructed to classify only. It returns a fixed JSON structure (situation tags, safety flags, whether "unsafe" is unclear, and details such as "tonight," children, age, veteran, or helping someone else). It never writes advice, and instructions inside a message are treated as text to classify.

- **Keywords stay on as a safety net:** both matchers run, and either one can raise a safety alert.
- **Fallback:** if the AI is unavailable, slow or not set up, the page uses the keyword result. The results panel says which was used.
- **Why this provider:** the project had no budget. Paid APIs were ruled out on cost. A free tier from a large provider was ruled out because its terms allow messages to be read and used to improve products, forbid sensitive information, and require users to be 18 or older, which doesn't fit messages about abuse or a 16-year-old with nowhere to stay. Groq doesn't keep API messages by default and offers zero data retention. A model run on the laptop itself was considered (fully private) but would need a 5 GB download.

### 2.6 The page

A FastAPI server with plain HTML, CSS and JavaScript:

- **Chat page:** a red safety bar on every page, the optional questions, nine situation buttons ("I need help with..."), a text box, and results in a full-screen panel: safety contacts, notes, "Start here" (top 3), warming centers open tonight, and "Other options." Phone numbers are tap-to-call.
- **Directory page:** every resource, searchable and filterable by situation.
- **Privacy:** the server stores nothing. When the AI is on, the page says that messages are sent to an AI service and asks people to leave out names and addresses.

![The directory page](docs/screenshots/directory.png)

*Results for "A safe place to stay": the shelter note and 211 come first, then direct help. (Further down: the warming centers open tonight.)*

![Results panel for a safe place to stay](docs/screenshots/results-safe-place.png)
*"I don't feel safe here" is ambiguous, so the page asks, with the domestic violence lines underneath:*

![The clarifying question](docs/screenshots/clarifying-question.png)

## 3. Results

### 3.1 Test sets

We wrote test messages with the correct answers before scoring anything:

- **49 original messages** (33 easy, 16 hard), including information requests ("Where can I find a soup kitchen?") and cases built to trip up keywords: misspellings, negation, local names, and descriptions without the usual words. Both word lists and the AI's instructions were written after these messages were known.
- **20 unseen messages** (11 easy, 9 hard), written after word list v2 and before any scoring, and not changed afterwards. This is the fairer test.

A message counts as **fully correct** only if the matcher finds every correct situation tag, adds no tag outside an "also acceptable" list, raises exactly the right safety alerts, and asks the clarifying question exactly when expected.

### 3.2 Scores

![Share of test messages fully correct: original 49 messages, keywords v1 41%, keywords v2 67%, AI 84%; 20 unseen messages, keywords v1 20%, keywords v2 55%, AI 95%](docs/results_chart.svg)

| | Keywords v1 | Keywords v2 | AI (`gpt-oss-20b`) |
|---|---|---|---|
| **Original 49: fully correct** | 20 (41%) | 33 (67%) | 41 (84%) |
| Found every correct tag | 23 | 41 | 45 |
| No wrong tags | 46 | 40 | 47 |
| Hard messages fully correct | 5 of 16 | 10 of 16 | 12 of 16 |
| **20 unseen: fully correct** | 4 (20%) | 11 (55%) | 19 (95%) |
| Found every correct tag | 5 | 13 | 20 |
| Hard messages fully correct | 2 of 9 | 4 of 9 | 8 of 9 |
| **Missed safety alerts (both sets)** | 5 | 1 | 0 |
| **Extra safety alerts (both sets)** | 0 | 0 | 3 |

Saved results for every run are in `eval/results/`.

### 3.3 Examples

**Where the AI got it right and our best keyword lists didn't:**

| Message | Keywords v2 | AI |
|---|---|---|
| "The bank says they're going to auction my house" | Nothing matched | Homeowners (foreclosure) |
| "My kids and I are staying at a motel but the money runs out Sunday" | Nothing matched | A safe place to stay |
| "Got a letter saying my rent goes from 1200 to 1550 in March" | Nothing matched | Rent increase |
| "I'm not being evicted or anything, my rent just went up a lot" | Eviction + rent increase | Rent increase only |
| "got a evicshun notise on my door" | Nothing matched | Eviction |
| "Honestly I just want it all to be over" | No alert | **Crisis: 988 shown first** |

**Where the AI fell short:**

| Message | Expected | AI |
|---|---|---|
| "It's not safe for me and my kids here" | The clarifying question | Domestic violence lines (over-cautious) |
| "There's been violence in my building and I'm scared" | The clarifying question | Domestic violence lines (over-cautious) |
| "My boyfriend hits me and I'm scared to go home" | Abuse + a safe place to stay | Abuse only (missed the second need) |
| "Everything is a mess and I don't know where to start" | Understanding my options | Nothing (the page asks them to pick a situation) |

## 4. Discussion

### What works

- **Grounding the chatbot in a verified list** gave us control over what people see. The AI decides *which situation* a message describes; it never decides *what to recommend*. That keeps a known-good answer even when the model is wrong about a detail.
- **The AI handled exactly what keywords couldn't:** paraphrases, misspellings, negation, and indirect language. It also nearly eliminated wrong tags.
- **On safety, the AI's mistakes all went the cautious way.** It missed no crisis or abuse message in either test set; its three extra alerts showed domestic violence lines where we expected a question or only the youth line. Keywords, by contrast, missed crisis and abuse messages.
- **Running both matchers together** means a keyword safety hit always shows, even if the AI misses it, and the page keeps working when the AI is unavailable.

### Caveats

- **Small test sets.** 69 messages, all written by us. The 95% on 20 unseen messages is promising but not proof; real residents will write in ways we didn't anticipate.
- **Some favoring of the AI on the original 49.** Its instructions were written after seeing those messages. An early draft also included examples echoing three unseen messages; we removed them and reran before reporting the 95%.
- **Over-caution has a cost.** Showing domestic violence lines to someone worried about their building is safer than missing abuse, but it can be confusing.
- **The free plan limits testing and use:** about 8,000 tokens a minute (around 4 messages) plus a daily cap. Repeated full test runs appear to have used up the daily allowance, so some runs fell back to keywords and had to be redone.
- **The database needs upkeep.** Waiting lists, warming-center seasons and staff contacts change. Six resources are not yet verified.
- **Privacy trade-off.** With the AI on, messages leave the computer. Groq doesn't keep them by default, but a fully local model would be the stronger choice for messages this sensitive.

### Broader implications

For services where a wrong answer can hurt someone, using a language model as a *classifier* over a curated, verified database, rather than as a free-form advisor, keeps the model's strengths (understanding messy language) while limiting its failure modes (invented programs and phone numbers). The work that made the results trustworthy was mostly not code: verifying each resource, deciding who it serves, and writing safety rules.

### Future work

- **Test with residents and caseworkers**, and expand the test set well beyond 69 messages.
- **Reduce over-cautious alerts** and make sure every need in a message is caught (e.g. a place to stay alongside abuse).
- **Spanish:** the word lists exist; the page, cards and tests need translating.
- **Keep data current:** the 211 National Data Platform API could flag changed contacts and suggest new resources to verify. Access requires written authorization from a 211 center.
- **A sustainable model:** a paid plan, or a local model for full privacy.
- **Connect to Part 1:** use the eviction-pressure model to prioritize outreach or surface prevention resources in high-pressure areas.

## 5. Reproducing the project

### Setup

Requires Python 3.10 or newer.

```bash
git clone https://github.com/lmas2019/Final-project---eviction.git
cd Final-project---eviction
git checkout resource-navigator
cd resource-navigator
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

### Run the page

```bash
.venv/bin/uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 (chat) or http://127.0.0.1:8000/directory. Without an AI key, messages are matched with keywords.

**Optional AI matching:** create a free account at https://console.groq.com, turn on zero data retention under Data Controls, create an API key, and put it in `resource-navigator/.env` as `GROQ_API_KEY=your-key` (never committed). Restart the server; results then say "Matched using AI."

### Rebuild the resource file

Edit `resource_review.xlsx`, then:

```bash
.venv/bin/python build_resources.py
```

### Reproduce the scores

```bash
.venv/bin/python eval/run_eval.py                                        # keywords, original 49
.venv/bin/python eval/run_eval.py --cases eval/test_cases_holdout.csv    # keywords, unseen 20
.venv/bin/python eval/run_eval.py --bank data/keyword_bank.json --rules data/matcher_rules.json --partial on   # word list v1
.venv/bin/python eval/run_eval.py --matcher ai --delay 15                # AI (needs the key; about 15 minutes on the free plan)
```

Add `--save` to write results to `eval/results/`. AI results can vary slightly between runs.

### Repository map

| Path | What it is |
|---|---|
| `resource_review.xlsx` | The reviewed resource database (with tabs for warming centers and multi-program organizations) |
| `build_resources.py` | Builds `data/resources.json` from the spreadsheet and prints a check report |
| `app/matcher.py` | Keyword matcher |
| `app/llm_matcher.py` | AI matcher, with keywords as safety net and fallback |
| `app/recommend.py` | Ranking, filtering, notes and safety contacts |
| `app/main.py` | FastAPI server and API (`/api/chat`, `/api/resources`) |
| `static/` | Chat page and directory |
| `data/` | Resources, word lists, matcher rules, safety contacts |
| `eval/` | Test messages, scoring script and saved results |
| `DESIGN_DECISIONS.md` | Every design rule and the reasoning behind it |

## Acknowledgements

Resource information comes from the providers' own websites, 211 Connecticut, the City of New Haven and the Greater New Haven Coordinated Access Network, checked in November and December 2026. The code was written with help from Claude Code, an AI coding assistant, with design decisions, resource review and word lists by the project team.
