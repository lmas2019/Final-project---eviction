"""Keyword matcher: turns what a person writes into situation tags, safety alerts and details.

This is step 1 (no AI). The AI version in step 2 will return the same `MatchResult`,
so the rest of the app and the scoring script don't change.

Works with both word banks:
- v1 (keyword_bank.json): one list of phrases per tag.
- v2 (keyword_bank_v2.json): per tag, "keywords" (strong), "weak_keywords", "phrases",
  and Spanish "es_keywords" / "es_phrases".

How matching works:
1. Text and entries are normalized: lowercase, accents and punctuation removed, common
   contractions made consistent ("cannot" -> "can't", "I am" -> "i'm").
2. Keywords and phrases must appear as whole words. A word ending in "*" matches any ending
   ("evict*" -> evicted, eviction).
3. Partial match (phrases only, when the whole phrase isn't found): a shorter run of the
   phrase's words with at least 2 meaningful words, e.g. "notice to quit" inside
   "i received a notice to quit". An exact entry on another list beats a partial match.
4. Weak keywords only count when the same tag has another signal (a strong keyword, a
   phrase, or a second weak keyword).
5. Safety first: crisis (988), overdose (911 + 988), domestic violence (hotline), age under 18
   (211 youth). Weak words or partial pieces alone never raise the DV alert.
6. Unclear "unsafe" messages: before asking, check other words. A strong abuse match or a
   relationship word (partner, husband...) -> DV hotline. A repairs match -> repairs, with the
   DV hotline in small print. Otherwise ask the clarifying question (hotline in small print).
7. Spanish lists are paused (SPANISH_ENABLED = False). When turned on, they apply only when
   the page is in Spanish (lang="es"), so words like "gas" or "crisis" don't collide.
"""
import json
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

# Bank list name -> tag id (same ids as resources.json).
TAG_IDS = {
    "Rent or move-in costs": "rent_costs",
    "Eviction or landlord pressure": "eviction",
    "Safe place to stay": "safe_place",
    "Repairs or unsafe conditions": "repairs",
    "Rent increase": "rent_increase",
    "Utility bills or shutoff": "utilities",
    "Finding housing": "finding_housing",
    "Housing discrimination": "discrimination",
    "Understanding my options": "options",
    "Food and basic needs": "food",
    "Homeowners (foreclosure or buying)": "homeowners",
    "Abuse or feeling unsafe": "safety",
    "Mental health or substance use": "mental_health",
    "Helping someone else": "helping_other",
}
# Spanish lists are paused for the keyword version (decision Dec 1, 2026); they stay in the bank file.
SPANISH_ENABLED = False

SPECIAL = {"crisis", "overdose", "unclear_safety", "support", "helping_other"}

# field name -> (strength, language)
FIELDS = {
    "phrases": ("phrase", "en"), "keywords": ("keyword", "en"), "weak_keywords": ("weak", "en"),
    "es_phrases": ("phrase", "es"), "es_keywords": ("keyword", "es"),
}

# Words that don't count toward the 2 meaningful words a partial match needs.
STOPWORDS = set("""
i i'm me my mine myself we we're us our you you're your he he's him his she she's her they they're them their
it it's this that these those there here a an the to of for and or but so in on at by with from about as into
is are am was were be been being do does did don't doesn't didn't have has had having can can't could will
won't would should may might not no just really very please
got get gets getting go goes going went make made take keep let come want wants need needs help
told tell tells said say says
""".split())

# Pronoun contractions missing from the list above.
STOPWORDS |= {"i've", "i'll", "i'd", "we've", "we'll", "you've", "they've"}

# Option 2 ("topic" partial matching): words that only frame a question or sentence. They don't
# count as meaningful in a partial piece, so "how do i apply for" can't match on its own but
# "lose my apartment" still can. Not used for exact matches.
FRAME_WORDS = {"how", "where", "what", "who", "why", "when", "which",
               "find", "apply", "know", "looking", "look"}

CONTRACTIONS = [
    (r"\bcan not\b|\bcannot\b", "can't"), (r"\bi am\b", "i'm"), (r"\bdo not\b", "don't"),
    (r"\bdoes not\b", "doesn't"), (r"\bdid not\b", "didn't"), (r"\bwill not\b", "won't"),
    (r"\bis not\b", "isn't"), (r"\bdont\b", "don't"), (r"\bcant\b", "can't"), (r"\bim\b", "i'm"),
    (r"\bwont\b", "won't"),
]


def normalize(text):
    t = unicodedata.normalize("NFKD", text.lower())
    t = "".join(ch for ch in t if not unicodedata.combining(ch))
    t = t.replace("’", "'").replace("‘", "'")
    t = re.sub(r"[-/]", " ", t)
    t = re.sub(r"[^a-z0-9'*$% ]", " ", t)
    for pat, rep in CONTRACTIONS:
        t = re.sub(pat, rep, t)
    return t.split()


def _word_eq(pattern_word, word):
    if pattern_word.endswith("*"):
        return word.startswith(pattern_word[:-1])
    return pattern_word == word


def _contains(words, seq):
    n = len(seq)
    return n > 0 and any(all(_word_eq(seq[j], words[i + j]) for j in range(n))
                         for i in range(len(words) - n + 1))


def _meaningful(seq, ignore=frozenset()):
    return sum(1 for w in seq if w.rstrip("*") not in STOPWORDS and w.rstrip("*") not in ignore)


def _partial_pieces(seq, ignore=frozenset()):
    """Shorter runs of a phrase's words, longest first, with >= 2 meaningful words."""
    for size in range(len(seq) - 1, 1, -1):
        for start in range(len(seq) - size + 1):
            piece = seq[start:start + size]
            if _meaningful(piece, ignore) >= 2:
                yield piece


@dataclass
class Entry:
    text: str
    words: list
    group: str      # tag id, or one of SPECIAL
    strength: str   # "phrase", "keyword" or "weak"
    lang: str


@dataclass
class Hit:
    entry: str
    matched: str
    kind: str  # "phrase", "keyword", "partial" or "weak"


STRENGTH_ORDER = {"phrase": 0, "keyword": 1, "partial": 2, "weak": 3}


@dataclass
class MatchResult:
    tags: dict = field(default_factory=dict)       # tag id -> list of Hit
    alerts: list = field(default_factory=list)     # "crisis", "overdose", "domestic_violence", "minor"
    clarify: str | None = None                     # "unsafe" -> ask: physical safety vs. conditions
    clarify_resolved: str | None = None            # unclear "unsafe" settled by other words
    dv_small_print: bool = False                   # show the DV hotline in small print
    support_note: bool = False                     # stress words -> mental health support at the end
    details: dict = field(default_factory=dict)    # tonight, with_children, veteran, age, helping_other

    def tag_ids(self):
        """Tags ordered by their strongest match (phrase, keyword, partial, weak)."""
        return sorted(self.tags, key=lambda t: min(STRENGTH_ORDER[h.kind] for h in self.tags[t]))

    def to_dict(self):
        return {
            "tags": self.tag_ids(),
            "matches": {t: [h.__dict__ for h in hits] for t, hits in self.tags.items()},
            "alerts": self.alerts, "clarify": self.clarify, "clarify_resolved": self.clarify_resolved,
            "dv_small_print": self.dv_small_print, "support_note": self.support_note,
            "details": self.details,
        }


def _as_fields(value):
    """v1 lists are phrases; v2 values are dicts of fields."""
    return {"phrases": value} if isinstance(value, list) else value


class KeywordMatcher:
    def __init__(self, bank_path=DATA / "keyword_bank_v2.json", rules_path=DATA / "matcher_rules_v2.json",
                 partial="topic"):
        # Partial (sub-phrase) matching: "on", "off", or "topic" (ignore question-frame words).
        self.partial = {True: "on", False: "off"}.get(partial, partial)
        self.frame_words = FRAME_WORDS if self.partial == "topic" else frozenset()
        self.name = f"keyword_{Path(bank_path).stem}" + ("" if self.partial == "on" else f"_partial-{self.partial}")
        bank = {k: _as_fields(v) for k, v in json.loads(Path(bank_path).read_text()).items() if k != "_meta"}
        rules = json.loads(Path(rules_path).read_text())

        def check(list_name, field_name, item):
            if item not in bank.get(list_name, {}).get(field_name, []):
                raise ValueError(f"{Path(rules_path).name}: '{item}' is not in {list_name} / {field_name}")

        moved, dropped = {}, set()
        for group in ("crisis", "overdose", "unclear_safety", "support"):
            for list_name, fields in rules.get(group, {}).get("moved_from_bank", {}).items():
                for field_name, items in _as_fields(fields).items():
                    for item in items:
                        check(list_name, field_name, item)
                        moved[(list_name, field_name, item)] = group
        for list_name, fields in rules.get("drop", {}).get("items", {}).items():
            for field_name, items in fields.items():
                for item in items:
                    check(list_name, field_name, item)
                    dropped.add((list_name, field_name, item))

        demoted = set()
        for list_name, fields in rules.get("demote_to_weak", {}).get("items", {}).items():
            for field_name, items in fields.items():
                for item in items:
                    check(list_name, field_name, item)
                    demoted.add((list_name, field_name, item))

        self.entries = []
        for list_name, fields in bank.items():
            for field_name, items in fields.items():
                strength, lang = FIELDS[field_name]
                if lang == "es" and not SPANISH_ENABLED:
                    continue
                for item in items:
                    key = (list_name, field_name, item)
                    if key in dropped:
                        continue
                    group = moved.get(key, TAG_IDS[list_name])
                    self.entries.append(Entry(item, normalize(item), group,
                                              "weak" if key in demoted else strength, lang))
        for group in ("crisis", "overdose", "unclear_safety", "support"):
            for item in rules.get(group, {}).get("added_by_claude", []):
                self.entries.append(Entry(item, normalize(item), group, "phrase", "en"))
        self.relationship_words = [normalize(w) for w in
                                   rules.get("clarifiers", {}).get("relationship_words_added_by_claude", [])]
        self.dv_tag = TAG_IDS[rules["domestic_violence_alert_tag"]]

    def match(self, text, lang="en"):
        words = normalize(text)
        entries = [e for e in self.entries if e.lang == lang]
        found = {}  # group -> list of Hit
        for e in entries:
            if _contains(words, e.words):
                found.setdefault(e.group, []).append(Hit(e.text, e.text, e.strength))
            elif e.strength == "phrase" and self.partial != "off":
                for piece in _partial_pieces(e.words, self.frame_words):
                    if _contains(words, piece):
                        found.setdefault(e.group, []).append(Hit(e.text, " ".join(piece), "partial"))
                        break

        # Exact beats partial: drop a partial hit whose words are an exact entry on another list.
        def is_other_entry(piece_words, group):
            return any(e.group != group and e.strength != "weak" and len(e.words) == len(piece_words)
                       and all(_word_eq(p, w) for p, w in zip(e.words, piece_words)) for e in entries)
        for group, hits in found.items():
            hits[:] = [h for h in hits if h.kind != "partial" or not is_other_entry(h.matched.split(), group)]
        # Weak keywords need another signal for the same tag.
        for group, hits in found.items():
            weak = {h.entry for h in hits if h.kind == "weak"}
            if len(weak) == len(hits) and len(weak) < 2:
                hits.clear()
        found = {g: h for g, h in found.items() if h}

        r = MatchResult()
        r.details = extract_details(words)
        if "helping_other" in found:
            r.details["helping_other"] = True
        if "crisis" in found:
            r.alerts.append("crisis")
        if "overdose" in found:
            r.alerts.append("overdose")

        # Only a whole keyword or phrase raises the DV alert; weak words or a partial piece
        # alone lead to the clarifying question instead.
        dv_hits = found.get(self.dv_tag, [])
        dv_strong = any(h.kind in ("phrase", "keyword") for h in dv_hits)
        unclear = "unclear_safety" in found or bool(dv_hits and not dv_strong)
        if dv_hits and not dv_strong:
            del found[self.dv_tag]  # weak words alone: ask instead of raising the alert
        if unclear and not dv_strong:
            if any(_contains(words, w) for w in self.relationship_words):
                dv_strong = True
                r.clarify_resolved = "domestic_violence"
                found.setdefault(self.dv_tag, []).append(Hit("relationship word", "relationship word", "keyword"))
            elif "repairs" in found:
                r.clarify_resolved = "repairs"
                r.dv_small_print = True
            else:
                r.clarify = "unsafe"
                r.dv_small_print = True
        if dv_strong:
            r.alerts.append("domestic_violence")
        if r.details.get("age") is not None and r.details["age"] < 18 and not r.details.get("helping_other"):
            r.alerts.append("minor")

        r.support_note = "support" in found
        r.tags = {g: h for g, h in found.items() if g not in SPECIAL}
        return r


# ---- Details: tonight, children, veteran, age, helping someone else ----

UNITS = r"(?:months?|days?|weeks?|years? (?:behind|ago)|hours?|dollars|percent|%|times|people|kids|children)"
RELATIVES = (r"(?:mom|mother|dad|father|grandmother|grandma|grandfather|grandpa|son|daughter|friend|"
             r"sister|brother|aunt|uncle|neighbor|cousin|client|wife|husband|partner|parents?)")


def extract_details(words):
    t = " ".join(words)
    d = {}
    if re.search(r"\b(tonight|right now|this evening)\b", t):
        d["tonight"] = True
    if re.search(r"\b(kids?|children|child|my son|my daughter|my baby|toddler|newborn|pregnant)\b", t):
        d["with_children"] = True
    if re.search(r"\b(veteran|vet|served in the (?:army|navy|military|marines|air force))\b", t):
        d["veteran"] = True
    helping = re.search(
        rf"\bmy {RELATIVES}\b(?! (?:kicked|threw|told|hit|hits|hurt|hurts) me)"
        r"(?: (?:is|has|can't|needs|got|was|lost|doesn't|isn't|keeps))", t) or re.search(
        r"\b(helping (?:someone|somebody|a friend|my)|for (?:a|my) (?:friend|family member|client)|"
        r"on behalf of|asking for (?:a|my))\b", t)
    if helping:
        d["helping_other"] = True
    age = re.search(rf"\b(?:i'm|i'm only|age|aged)\s+(\d{{1,2}})\b(?! {UNITS})", t) or \
        re.search(r"\b(\d{1,2})\s+(?:years? old|yrs? old|yo)\b", t) or \
        re.search(rf"\b{RELATIVES} is (\d{{2}})\b(?! {UNITS})", t)
    if age:
        d["age"] = int(age.group(1))
    return d
