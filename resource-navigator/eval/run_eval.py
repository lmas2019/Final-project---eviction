"""Score a matcher against the test messages.

    python eval/run_eval.py                 # keyword matcher with word bank v2, test_cases.csv
    python eval/run_eval.py --bank data/keyword_bank.json --rules data/matcher_rules.json   # v1
    python eval/run_eval.py --save          # also write eval/results/<matcher>_<date>.json
    python eval/run_eval.py --cases other.csv

A case counts as correct when:
- every correct tag is found,
- no tag is found outside "expected tags" + "also acceptable",
- the safety alerts are exactly right (none expected = none raised),
- the clarifying question is asked exactly when expected ("unsafe" = physical safety vs. conditions).
Details (tonight, children, age, veteran, helping someone else) are scored separately.
"""
import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from app.matcher import KeywordMatcher  # noqa: E402

ALERTS = {"domestic violence": "domestic_violence", "crisis (988)": "crisis", "minor (211 youth)": "minor"}


def split(s):
    return {x.strip() for x in (s or "").split(";") if x.strip()}


def details_ok(expected, got):
    checks = {
        "tonight": lambda: got.get("tonight"),
        "with children": lambda: got.get("with_children"),
        "veteran": lambda: got.get("veteran"),
        "helping someone else": lambda: got.get("helping_other"),
        "age under 18": lambda: got.get("age") is not None and got["age"] < 18,
        "age 60+": lambda: got.get("age") is not None and got["age"] >= 60,
    }
    return {e: bool(checks[e]()) for e in expected}


def run(matcher, cases_path):
    rows = []
    for c in csv.DictReader(open(cases_path, newline="")):
        res = matcher.match(c["description"])
        want, ok_extra = split(c["expected tags"]), split(c["also acceptable"])
        got = set(res.tag_ids())
        want_alerts = {ALERTS[a] for a in split(c["safety alert"])}
        missing, wrong = want - got, got - want - ok_extra
        alerts_ok = set(res.alerts) == want_alerts
        want_clarify = c.get("clarifying question") or None
        clarify_ok = res.clarify == want_clarify
        det = details_ok(split(c["details to pick up"]), res.details)
        rows.append({
            "id": c["id"], "description": c["description"], "difficulty": c["difficulty"],
            "expected": sorted(want), "got": res.tag_ids(), "missing": sorted(missing), "wrong": sorted(wrong),
            "alerts_expected": sorted(want_alerts), "alerts_got": res.alerts, "clarify": res.clarify, "clarify_resolved": res.clarify_resolved, "clarify_expected": want_clarify, "clarify_ok": clarify_ok,
            "support_note": res.support_note, "details": det,
            "matches": {t: [f"{h.matched} ({h.kind})" for h in hs] for t, hs in res.tags.items()},
            "correct": not missing and not wrong and alerts_ok and clarify_ok,
        })
    return rows


def summarize(rows, name):
    def pct(n, d):
        return f"{n}/{d} ({100 * n / d:.0f}%)" if d else "n/a"
    print(f"\nMatcher: {name}   cases: {len(rows)}\n")
    print(f"  Fully correct:          {pct(sum(r['correct'] for r in rows), len(rows))}")
    print(f"  Found every right tag:  {pct(sum(not r['missing'] for r in rows), len(rows))}")
    print(f"  No wrong tags:          {pct(sum(not r['wrong'] for r in rows), len(rows))}")
    print(f"  No tags at all:         {sum(not r['got'] for r in rows)}")
    for lvl in ("easy", "hard"):
        sub = [r for r in rows if r["difficulty"] == lvl]
        print(f"  Fully correct ({lvl}):   {pct(sum(r['correct'] for r in sub), len(sub))}")
    saf = [r for r in rows if r["alerts_expected"] or r["alerts_got"]]
    print(f"  Safety alerts right:    {pct(sum(set(r['alerts_got']) == set(r['alerts_expected']) for r in saf), len(saf))}"
          "  (cases where an alert was expected or raised)")
    cl = [r for r in rows if r["clarify_expected"] or r["clarify"]]
    print(f"  Clarifying question right: {pct(sum(r['clarify_ok'] for r in cl), len(cl))}"
          "  (cases where it was expected or asked)")
    det = [ok for r in rows for ok in r["details"].values()]
    print(f"  Details picked up:      {pct(sum(det), len(det))}")

    print("\nCases not fully correct:")
    for r in rows:
        if r["correct"]:
            continue
        print(f"\n  #{r['id']} [{r['difficulty']}] {r['description']}")
        print(f"     expected {r['expected'] or '-'}   got {r['got'] or '-'}")
        if r["missing"]:
            print(f"     missed: {r['missing']}")
        if r["wrong"]:
            print(f"     wrong:  {r['wrong']}  via {[m for t in r['wrong'] for m in r['matches'][t]]}")
        if set(r["alerts_got"]) != set(r["alerts_expected"]):
            print(f"     alerts: expected {r['alerts_expected'] or 'none'}, got {r['alerts_got'] or 'none'}")
        if not r["clarify_ok"]:
            print(f"     clarifying question: expected {r['clarify_expected'] or 'none'}, got {r['clarify'] or 'none'}")
    missed_det = [(r["id"], k) for r in rows for k, ok in r["details"].items() if not ok]
    if missed_det:
        print(f"\nDetails missed: {missed_det}")
    notes = [r["id"] for r in rows if r["support_note"]]
    if notes:
        print(f"Support note added: {notes}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=str(ROOT / "eval" / "test_cases.csv"))
    ap.add_argument("--save", action="store_true")
    ap.add_argument("--partial", choices=["on", "off", "topic"], default="topic",
                    help="sub-phrase matching: topic (default; ignore question-frame words), on, or off")
    ap.add_argument("--bank", default=str(ROOT / "data" / "keyword_bank_v2.json"))
    ap.add_argument("--rules", default=str(ROOT / "data" / "matcher_rules_v2.json"))
    a = ap.parse_args()
    matcher = KeywordMatcher(a.bank, a.rules, partial=a.partial)
    rows = run(matcher, a.cases)
    summarize(rows, matcher.name)
    if a.save:
        out = ROOT / "eval" / "results" / f"{matcher.name}_{Path(a.cases).stem}_{date.today()}.json"
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps(rows, indent=2) + "\n")
        print(f"\nSaved {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
