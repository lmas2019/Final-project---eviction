"""Resource navigator web app.

    cd resource-navigator
    pip install -r requirements.txt
    uvicorn app.main:app --reload        # then open http://127.0.0.1:8000

Privacy: messages are never stored or logged by this app. If GROQ_API_KEY is set, a message is
sent to Groq to be classified (see app/llm_matcher.py); otherwise it's matched locally by keywords.
"""
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .llm_matcher import AIMatcher
from .recommend import Recommender

STATIC = Path(__file__).resolve().parent.parent / "static"

app = FastAPI(title="New Haven Housing Resource Navigator")
# Uses the AI matcher when GROQ_API_KEY is set in .env; otherwise (or if a call fails) keywords.
matcher = AIMatcher()
recommender = Recommender()

# Situation buttons on the page -> tags (same ids as the matcher).
SITUATIONS = {
    "rent_costs": ["rent_costs"],
    "eviction": ["eviction"],
    "safe_place": ["safe_place"],
    "repairs_or_increase": ["repairs", "rent_increase"],
    "utilities": ["utilities"],
    "finding_housing": ["finding_housing"],
    "discrimination": ["discrimination"],
    "options": ["options"],
    "food": ["food"],
}


class Answers(BaseModel):
    household: str | None = None   # just_me | with_children
    gender: str | None = None      # woman | man | another | prefer_not
    age_group: str | None = None   # under_18 | 18_24 | 25_59 | 60_plus
    veteran: str | None = None     # yes | no


class ChatRequest(BaseModel):
    message: str | None = Field(default=None, max_length=2000)
    situation: str | None = None          # a situation button
    clarify_answer: str | None = None     # "physical" | "conditions"
    helping_other: bool = False
    answers: Answers = Answers()


@app.post("/api/chat")
def chat(req: ChatRequest):
    if req.message and req.message.strip():
        match = matcher.match(req.message).to_dict()
    else:
        match = {"tags": [], "alerts": [], "details": {}}
    if req.situation in SITUATIONS:
        match["tags"] = list(dict.fromkeys(match["tags"] + SITUATIONS[req.situation]))
    if req.helping_other:
        match.setdefault("details", {})["helping_other"] = True
    if req.clarify_answer and match.get("clarify") == "unsafe":
        match["clarify"] = None
        match["dv_small_print"] = True
        if req.clarify_answer == "physical":
            match["alerts"] = list(dict.fromkeys(match["alerts"] + ["domestic_violence"]))
            match["tags"] = list(dict.fromkeys(["safety", "safe_place"] + match["tags"]))
        else:
            match["tags"] = list(dict.fromkeys(["repairs"] + match["tags"]))
    result = recommender.recommend(match, req.answers.model_dump())
    result["picked_up"] = match.get("details", {})
    result["matched_by"] = matcher.last_source if (req.message and req.message.strip()) else "button"
    return result


@app.get("/api/status")
def status():
    """Lets the page show the right privacy note."""
    return {"ai": matcher.available}


@app.get("/api/resources")
def resources():
    """Everything for the directory page (chatbot and directory-only resources)."""
    cards = [recommender.card(r) for r in recommender.resources]
    for c, r in zip(cards, recommender.resources):
        c["tags"] = r.get("tags", [])
        c["directory_only"] = r.get("show_in") == "directory"
        c["season"] = r.get("season")
    return {"tags": recommender.tag_labels, "resources": cards}


@app.middleware("http")
async def no_cache_static(request, call_next):
    """Always serve the latest page files while we're still changing them."""
    response = await call_next(request)
    if request.url.path == "/" or request.url.path == "/directory" or request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-cache"
    return response


app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.get("/directory")
def directory():
    return FileResponse(STATIC / "directory.html")
