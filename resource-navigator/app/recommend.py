"""Turn a match (tags, alerts, details) plus the person's optional answers into what the page shows.

Rules (see DESIGN_DECISIONS.md):
- Safety first: crisis / overdose / domestic violence / under-18 contacts come before anything else.
- Never hide a matching resource for ranking reasons; only drop ones the person clearly can't use
  (e.g. a women-only program for someone who said "man"). Unknown answers never hide anything.
- Order: programs made for a group the person said they're in (e.g. veterans' help for a veteran)
  -> fit (how many of the person's tags it matches) -> open to anyone before programs limited
  to a group (unless the person said they're in it) -> applications open before closed ->
  resource type (direct help first) -> accessibility score.
- A safe place to stay goes through 211: the 211 card comes first, with the CAN tip. Evenings
  and weekends, also show the walk-in warming centers open tonight.
- Every card states its limits, because every question is skippable.
"""
import json
from datetime import datetime, time
from pathlib import Path
from zoneinfo import ZoneInfo

DATA = Path(__file__).resolve().parent.parent / "data"
TZ = ZoneInfo("America/New_York")
TYPE_RANK = {"Direct support": 0, "Referral / navigation": 1, "Information / self-help": 2}
START_HERE = 3
ID_211 = "r42"
MENTAL_HEALTH_SUPPORT = "r25-3"  # Cornell Scott walk-in treatment: open to anyone

NOTES = {
    "rent_costs": ("Direct help paying back rent is limited in New Haven right now. The options below can "
                   "help you look for funds, get legal help, or work out a plan, but none can promise money."),
    "safe_place": ("Most New Haven shelters take people only through 211. Call 211 and press 3, and ask for "
                   "a Coordinated Access Network (CAN) housing appointment. If a program below asks you to, "
                   "mention it by name."),
    "repairs": ("A complaint to the city can lead to an inspection. It won't get you money or relocation, "
                "and it won't stop an eviction on its own; legal help can tell you about your options."),
}


def load_json(name):
    return json.loads((DATA / name).read_text())


class Recommender:
    def __init__(self):
        data = load_json("resources.json")
        self.tag_labels = data["tags"]
        self.resources = data["resources"]
        self.by_id = {r["id"]: r for r in self.resources}
        self.safety = {k: v for k, v in load_json("safety_contacts.json").items() if not k.startswith("_")}

    # ---- eligibility: only drop what the person clearly can't use ----

    @staticmethod
    def eligible(r, answers):
        e = r.get("eligibility") or {}
        household, gender = answers.get("household"), answers.get("gender")
        age_group, veteran = answers.get("age_group"), answers.get("veteran")
        if e.get("household") == "with_children" and household == "just_me":
            return False
        if e.get("household") == "without_children" and household == "with_children":
            return False
        if e.get("gender") in ("woman", "man") and gender in ("woman", "man") and e["gender"] != gender:
            return False
        if e.get("veterans_only") and (veteran == "no" or age_group == "under_18"):
            return False
        ranges = {"under_18": (0, 17), "18_24": (18, 24), "25_59": (25, 59), "60_plus": (60, 120)}
        if age_group in ranges:
            lo, hi = ranges[age_group]
            if e.get("min_age") is not None and hi < e["min_age"]:
                return False
            if e.get("max_age") is not None and lo > e["max_age"]:
                return False
        return True

    # ---- cards ----

    def card(self, r, matched_tags=()):
        name = r["organization"] + (f": {r['program']}" if r.get("program") else "")
        limits = [x for x in (r.get("limited_to"),) if x]
        e = r.get("eligibility") or {}
        if e.get("veterans_only"):
            limits.append("Veterans only")
        if r.get("kind") == "warming_center":
            limits.append(r.get("who_for") or "Adults 18+")
        return {
            "id": r["id"], "name": name, "kind": r.get("kind", "resource"),
            "type": r.get("resource_type"), "what": r.get("what"), "who_for": r.get("who_for"),
            "how_to_reach": r.get("how_to_reach"), "website": r.get("website"),
            "phone": r.get("phone"), "address": r.get("address"), "hours": r.get("hours"),
            "entry_rules": r.get("entry_rules"), "accessibility": r.get("accessibility"),
            "family_note": r.get("family_note"), "call_ahead": r.get("call_ahead"),
            "languages": r.get("languages"), "service_area": r.get("service_area"),
            "limits": limits, "ages": r.get("ages_label"),
            "status": r.get("status"), "status_note": r.get("status_note"),
            "verified": r.get("verified", True),
            "matched": [self.tag_labels.get(t, t) for t in matched_tags],
        }

    # ---- time ----

    @staticmethod
    def is_211_specialist_hours(now):
        return now.weekday() < 5 and time(8, 30) <= now.time() < time(16, 0)

    def warming_centers_open(self, now):
        today = now.date().isoformat()
        sites = [r for r in self.resources if r.get("kind") == "warming_center"
                 and r["season"]["start"] and r["season"]["start"] <= today <= r["season"]["end"]]
        return sorted(sites, key=lambda r: (r.get("town") != "New Haven", r["organization"]))

    # ---- main entry ----

    def recommend(self, match, answers=None, now=None):
        """match: MatchResult.to_dict() (or the same shape built from button choices)."""
        answers = dict(answers or {})
        now = now or datetime.now(TZ)
        details = match.get("details", {})
        if details.get("age") is not None and not answers.get("age_group"):
            a = details["age"]
            answers["age_group"] = ("under_18" if a < 18 else "18_24" if a < 25 else "25_59" if a < 60 else "60_plus")
        if details.get("with_children") and not answers.get("household"):
            answers["household"] = "with_children"
        if details.get("veteran") and not answers.get("veteran"):
            answers["veteran"] = "yes"

        tags = list(match.get("tags", []))
        alerts = list(match.get("alerts", []))
        if answers.get("age_group") == "under_18" and "minor" not in alerts and not details.get("helping_other"):
            alerts.append("minor")
        out = {
            "alerts": [{"type": a, "contacts": self.safety.get(a, [])} for a in alerts],
            "clarify": None, "start_here": [], "other_options": [], "warming_centers": [],
            "notes": [], "support": [], "tags": [self.tag_labels.get(t, t) for t in tags],
            "answers_used": answers,
        }
        if match.get("clarify") == "unsafe":
            out["clarify"] = {
                "question": ("It sounds like you feel unsafe. Are you worried about your physical safety, "
                             "or are your apartment or building conditions unsafe?"),
                "options": [{"label": "My physical safety", "value": "physical"},
                            {"label": "The conditions where I live", "value": "conditions"}],
                "small_print": self.safety["domestic_violence"],
            }
            return out  # wait for the answer before showing resources
        if match.get("dv_small_print"):
            out["small_print"] = self.safety["domestic_violence"]

        minor = "minor" in alerts
        candidates = []
        for r in self.resources:
            if r.get("show_in") != "chatbot" or r.get("kind") == "warming_center":
                continue
            fit = [t for t in r.get("tags", []) if t in tags]
            if not fit or not self.eligible(r, answers):
                continue
            candidates.append((r, fit))

        def limited(r):
            """Limited to a group the person hasn't said they're in."""
            e = r.get("eligibility") or {}
            if e.get("veterans_only"):
                return answers.get("veteran") != "yes"
            if e.get("household") == "with_children" and answers.get("household") == "with_children":
                return False
            if "mental_health" in r.get("tags", []) and "mental_health" in tags:
                return False
            label = r.get("limited_to") or ""
            # "New Haven tenants/residents" is a service area, not a group: everyone here is in New Haven.
            return bool(label) and not label.startswith("New Haven ")

        def made_for_them(r):
            """A program for a group the person said they're in (e.g. veterans' help for a veteran)."""
            e = r.get("eligibility") or {}
            return bool((e.get("veterans_only") and answers.get("veteran") == "yes")
                        or (e.get("household") == "with_children" and answers.get("household") == "with_children"))

        def key(item):
            r, fit = item
            pinned = 0 if (r["id"] == ID_211 and "safe_place" in tags) else 1
            closed = 1 if r.get("status") == "applications_closed" else 0
            return (pinned, 0 if made_for_them(r) else 1, -len(fit), limited(r), closed,
                    TYPE_RANK.get(r.get("resource_type"), 3),
                    -(r.get("score", {}).get("total") or 0))
        candidates.sort(key=key)
        cards = [self.card(r, fit) for r, fit in candidates]
        out["start_here"], out["other_options"] = cards[:START_HERE], cards[START_HERE:]

        if "safe_place" in tags and not minor:
            sites = self.warming_centers_open(now)
            if sites:
                out["warming_centers"] = [self.card(s) for s in sites]
            if not self.is_211_specialist_hours(now):
                out["notes"].append("211's housing specialists (press 3) work Monday-Friday, 8:30 am-4 pm. "
                                    "Right now, the walk-in warming centers below may be the fastest way to a "
                                    "warm place tonight. Call ahead to check there is space.")
        for t in tags:
            if t in NOTES:
                out["notes"].append(NOTES[t])
        if not tags and not alerts:
            out["notes"].append("We couldn't tell what kind of help you need from that. Try picking one of "
                                "the situations, or describe it in a few more words. You can also call 211 "
                                "any time.")
        if match.get("support_note"):
            out["support"] = self.safety["crisis"] + [self.card(self.by_id[MENTAL_HEALTH_SUPPORT])]
        return out
