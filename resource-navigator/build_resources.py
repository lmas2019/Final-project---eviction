"""Build the chatbot's resource file from the review spreadsheet.

    python build_resources.py            # reads resource_review.xlsx, writes data/resources.json

The spreadsheet stays the source of truth: edit it, then re-run this script.
Prints a check report (missing tags, missing contacts, unverified rows, etc.).

What it does:
- Skips rows marked Removed. Directory-only rows are kept but never shown by the chatbot.
- Splits multi-program organizations (CAANH, Cornell Scott, The Connection, DOH) into
  programs, using PROGRAM_SPLITS below (drawn from the sheet's program tabs).
- Adds each walk-in warming center as its own entry with season dates and hours.
- Never copies "Additional notes" (they hold INTERNAL info); strips staff emails from contacts.
- Marks rows not yet reviewed by a person as verified = false.
"""
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

from openpyxl import load_workbook

HERE = Path(__file__).parent
XLSX = HERE / "resource_review.xlsx"
OUT = HERE / "data" / "resources.json"

# Sheet tag label -> stable id used by the chatbot. Keep in step with the "Tags guide" tab.
TAGS = {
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
    "Mental health or substance use (only if the person mentions it)": "mental_health",
}

# Emails that are fine to show: role inboxes, not named staff.
SHOWABLE_EMAIL = re.compile(r"^(info|admin|hcvinquiries|deep\.weatherization)@", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"(?:1-)?\(?\d{3}\)?[\s.-]\d{3}[-.]\d{4}(?:\s*x\d+)?|1-8\d\d-\d{3}-\d{4}")
DATE = re.compile(r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* (\d{1,2}), (\d{4})")
UNVERIFIED = ("NOT YET REVIEWED", "Not yet fully reviewed", "USER TO SPOT-CHECK", "UNVERIFIED")

# Organizations split into programs. Each program overrides the org row's fields; anything
# not given is inherited (scores are inherited until programs are rated separately).
PROGRAM_SPLITS = {
    6: [  # CAANH
        dict(program="Energy assistance", tags=["utilities"],
             what="Help paying heating and utility bills (CT Energy Assistance Program); online application.",
             how="Energy assistance line: 203-285-8018. Online application on the CAANH website."),
        dict(program="Rental assistance and case management", tags=["rent_costs", "eviction", "options"],
             what="Rental assistance through case management. Not a guaranteed rent payment.",
             how="Call 203-387-7700 for an in-person appointment, or submit the online case-management form."),
        dict(program="Passport Transitional Services", tags=["safe_place", "rent_costs", "eviction"],
             what="Respite, housing connections, and rent or deposit help.",
             who="New Haven residents with a notice to quit or an eviction notice, or who are unsheltered in New Haven. No income requirement.",
             limited_to="New Haven residents with a notice to quit, an eviction notice, or no place to stay",
             how="Call CAANH: 203-387-7700.", check="Confirm 203-387-7700 is the right number for Passport."),
    ],
    25: [  # Cornell Scott-Hill Health Center
        dict(program="Therapeutic Living (149 Minor St)", tags=["safe_place", "mental_health"],
             what="40-bed therapeutic shelter for men and 12-bed recovery house for women, for people in recovery.",
             how="Screening form on the Cornell Scott website; call 203-503-3350.",
             limited_to="People in addiction recovery. Shelter: men. Recovery house: women.",
             gender="Varies by program"),
        dict(program="Street Medicine", tags=["mental_health"],
             what="Health care for people experiencing homelessness, regardless of insurance. Helps with vital documents and supports people once 211 assigns a housing case manager. Does not provide housing.",
             how="Clinic: 266 State St, 3rd Floor, Wed & Fri 1:30-4:30 pm. Call 203-503-3000.",
             limited_to="People experiencing homelessness"),
        dict(program="Addiction and mental health treatment", tags=["mental_health"],
             what="24/7 inpatient detox (232 Cedar St), walk-in methadone with same-day appointments, Suboxone/Vivitrol, outpatient therapy. Sliding fee for uninsured; accepts Medicaid/HUSKY.",
             how="Detox and methadone: 203-503-3300 (detox 24/7). Outpatient and walk-in appointments at 149 Minor St: 203-503-3350."),
    ],
    15: [  # The Connection (New Haven programs only)
        dict(program="Recovery House", tags=["finding_housing", "mental_health"],
             what="Sober transitional living with case management.",
             who="Low-income adults with substance use disorders who attend 12-step and outpatient/IOP treatment.",
             limited_to="Adults in substance use recovery",
             how="Call the program manager for information or to make a referral: (203) 946-3081."),
        dict(program="Supportive housing in New Haven", tags=["finding_housing", "mental_health"],
             what="Supportive housing with case management at Norton Court, Ondusky Center, Pendleton House, Ross Center and West Village; street outreach.",
             how="Referrals come only through 211 and the community-wide wait list: call 211 and ask for a CAN housing appointment."),
        dict(program="HERO (in-home support)", tags=["mental_health"], show_in="directory",
             what="In-home case management and life skills to help people keep subsidized housing.",
             how="Referral through DMHAS Housing Services."),
    ],
    35: [  # CT Department of Housing (211 option 3 is the 211 row; ERAP is permanently closed)
        dict(program="Security Deposit Guarantee", tags=["rent_costs", "finding_housing"],
             what="A written guarantee to a landlord for up to 2 months' rent as a security deposit. Not cash.",
             who="People documented as chronically homeless or leaving shelter; Section 8 Mobility participants; low-income families in hardship.",
             how="You can't apply directly: ask for a referral from the Coordinated Access Network by calling 211."),
        dict(program="Rental Assistance Program (RAP)", tags=["finding_housing"], status="applications_closed",
             status_note="The waiting list is closed right now (checked Nov 30, 2026). The program still exists; sign up for alerts to hear when it reopens.",
             what="Monthly state rent subsidy paid to the landlord.",
             how="Sign up for alerts when any CT waiting list opens: https://www.cthcvp.org/notifications"),
        dict(program="State Section 8 (Housing Choice Voucher)", tags=["finding_housing"], status="applications_closed",
             status_note="The waiting list is closed right now (checked Nov 30, 2026). The program still exists; sign up for alerts to hear when it reopens.",
             what="Federal rent subsidy paid to the landlord; tenant pays at most 30% of income.",
             how="Sign up for alerts when any CT Section 8 list opens: https://www.cthcvp.org/notifications"),
        dict(program="CT811 supportive housing", tags=["finding_housing"],
             what="Supportive housing for adults with disabilities.", ages="18-62",
             limited_to="Adults 18-62 with disabilities",
             how="Referral from DSS, DMHAS or the Coordinated Access Network (call 211)."),
        dict(program="Recovery Housing Program", tags=["mental_health"],
             what="Recovery housing beds.", limited_to="People in substance use treatment",
             how="Your treatment provider requests the bed."),
        dict(program="HIV/AIDS housing", tags=["finding_housing"], show_in="directory",
             what="Grants for individual apartments.", limited_to="People living with HIV/AIDS",
             how="Contact DOH program staff: 860-270-8081.", check="DOH page is archived; status unclear."),
        dict(program="Renter's rebate", tags=["rent_costs"],
             what="Yearly partial reimbursement for renters.",
             limited_to="Renters 65+, or 18+ with a permanent disability",
             how="See the OPM renters' rebate page: https://portal.ct.gov/opm/igpp/grants/tax-relief-grants/renters--rebate-for-elderly-disabled-renters-tax-relief-program"),
    ],
}

# "Applications closed" never means the organization is shut down. Plain wording for cards;
# rows whose Monitor column says CLOSED but aren't listed here get a generic note.
APPLICATIONS_CLOSED = {
    29: "Homeownership applications are closed right now (checked Nov 30, 2026). Habitat is still "
        "operating: join their email list to hear when applications reopen.",
    34: "The Section 8 (Housing Choice Voucher) waiting list is closed right now (since May 1, 2026). "
        "Elm City Communities is still operating; call to ask about the public housing waiting list.",
}

# Rows shown on the 211 card rather than as their own chatbot card.
SHOWN_WITH_211 = {43}


def text(v):
    return " ".join(str(v).split()) if v not in (None, "") else None


def clean_contact(s, report, label):
    """Remove staff emails from text people will see."""
    if not s:
        return s
    for e in EMAIL.findall(s):
        if not SHOWABLE_EMAIL.match(e):
            report["emails removed"].append(f"{label}: {e}")
            s = s.replace(e, "(staff email on website)" if "sign-up" in s.lower() else "")
    s = s.replace("Email: .", "").replace(",.", ".").replace(", .", ".")
    return re.sub(r"\s+([,.;])", r"\1", re.sub(r"\s{2,}", " ", s)).strip(" ;,")


def parse_ages(s):
    """Only clear patterns become a hard filter; anything else stays a label."""
    if not s or s.strip().lower() == "any":
        return None, None, True
    if m := re.fullmatch(r"(\d+)\+", s.strip()):
        return int(m[1]), None, True
    if m := re.fullmatch(r"(\d+)-(\d+)", s.strip()):
        return int(m[1]), int(m[2]), True
    return None, None, False


def eligibility(household, gender, ages, veterans):
    lo, hi, parsed = parse_ages(ages)
    return {
        "household": {"Families with children": "with_children",
                      "Adults without children": "without_children"}.get(household),
        "gender": {"Women only": "woman", "Men only": "man"}.get(gender),
        "min_age": lo, "max_age": hi,
        "veterans_only": veterans == "Yes",
    }, parsed


def last_checked(notes):
    m = DATE.search(notes or "")
    if not m:
        return None
    return datetime.strptime(f"{m[1]} {m[2]} {m[3]}", "%b %d %Y").date().isoformat()


def build():
    wb = load_workbook(XLSX)
    ws = wb["Resources"]
    head = {c.value: i for i, c in enumerate(ws[4]) if c.value}
    report = {k: [] for k in ("no tags", "no contact", "not verified", "unknown tag",
                              "ages kept as label only", "emails removed", "to check",
                              "no score")}
    out = []
    for row in ws.iter_rows(min_row=5, values_only=True):
        g = lambda h: text(row[head[h]])
        num = row[head["#"]]
        if num is None or g("Show in") == "Removed":
            continue
        org, notes = g("Organization"), g("Additional notes") or ""
        label = f"#{num} {org}"
        tags = []
        for t in (g("Situation tags (DRAFT)") or "").split(";"):
            t = t.strip()
            if t:
                if t in TAGS:
                    tags.append(TAGS[t])
                else:
                    report["unknown tag"].append(f"{label}: {t}")
        show = g("Show in")  # blank means "Chatbot + directory"
        show = "directory" if show == "Directory only" or num in SHOWN_WITH_211 else "chatbot"
        verified = not any(u in notes for u in UNVERIFIED)
        ratings = [row[head[h]] for h in ("Direct access (1-3)", "Capacity (1-3)", "Clear next step (1-3)")]
        score = sum(ratings) if all(isinstance(r, int) for r in ratings) else None
        monitor = g("Monitor (what changes)")
        status = "applications_closed" if monitor and "CLOSED" in monitor else "open"
        status_note = None
        if status == "applications_closed":
            status_note = APPLICATIONS_CLOSED.get(num)
            if not status_note and num not in PROGRAM_SPLITS:  # split programs set their own
                status_note = "Some applications or waiting lists are closed right now. The organization is still operating."
                report["to check"].append(f"{label}: write a plain 'applications closed' note")
        if g("Organization") and "Eviction Prevention Fund" in org:
            status = "unverified"
        base = {
            "id": f"r{num}", "row": num, "organization": org, "program": None,
            "kind": "resource", "resource_type": g("Resource type"), "show_in": show,
            "verified": verified, "status": status,
            "status_note": status_note,
            "tags": tags, "journey_phases": [p.strip() for p in (g("Journey phase") or "").split(";") if p.strip()],
            "who_for": g("Who it's for"), "what": g("What they provide"),
            "how_to_reach": clean_contact(g("Contact"), report, label),
            "website": g("Website"), "languages": g("Languages"),
            "service_area": g("Service area"), "limited_to": g("Limited to (label shown)"),
            "ages_label": g("Ages"), "gender_label": g("Gender"),
            "score": {"direct_access": ratings[0], "capacity": ratings[1],
                      "clear_next_step": ratings[2], "total": score},
            "last_checked": last_checked(notes),
        }
        base["eligibility"], parsed = eligibility(g("Household"), g("Gender"), g("Ages"), g("Veterans only"))
        if not parsed:
            report["ages kept as label only"].append(f"{label}: {g('Ages')}")

        entries = [base]
        if num in PROGRAM_SPLITS:
            entries = []
            for i, p in enumerate(PROGRAM_SPLITS[num], 1):
                e = {**base, "id": f"r{num}-{i}", "program": p["program"], "tags": p["tags"],
                     "what": p["what"], "how_to_reach": p["how"],
                     "who_for": p.get("who", base["who_for"]),
                     "limited_to": p.get("limited_to", base["limited_to"]),
                     "show_in": p.get("show_in", base["show_in"]),
                     "status": p.get("status", "open"), "status_note": p.get("status_note"),
                     "score_inherited": True}
                if "ages" in p or "gender" in p:
                    e["eligibility"], _ = eligibility(g("Household"), p.get("gender", g("Gender")),
                                                     p.get("ages", g("Ages")), g("Veterans only"))
                if "check" in p:
                    report["to check"].append(f"{label} / {p['program']}: {p['check']}")
                entries.append(e)

        for e in entries:
            name = f"{label}" + (f" / {e['program']}" if e["program"] else "")
            if e["show_in"] == "chatbot":
                if not e["tags"]:
                    report["no tags"].append(name)
                if not e["how_to_reach"] and not e["website"]:
                    report["no contact"].append(name)
                if score is None:
                    report["no score"].append(name)
            if not e["verified"]:
                report["not verified"].append(name)
        out.extend(entries)

    out.extend(warming_centers(wb["Warming centers 2026-27"]))
    return out, report


def warming_centers(ws):
    head = None
    for row in ws.iter_rows(values_only=True):
        if row[0] == "Site":
            head = {h: i for i, h in enumerate(row) if h}
            continue
        if not head or not row[0]:
            continue
        g = lambda h: text(row[head[h]])
        d = lambda h: row[head[h]].date().isoformat() if isinstance(row[head[h]], datetime) else None
        yield {
            "id": "wc-" + re.sub(r"[^a-z0-9]+", "-", row[0].lower()).strip("-"),
            "kind": "warming_center", "organization": row[0], "program": "Walk-in warming center",
            "town": g("Town"), "address": f"{g('Address')}, {g('Town')}",
            "phone": g("Phone"), "hours": g("Hours"),
            "season": {"start": d("Season start"), "end": d("Season end")},
            "who_for": g("Who"), "entry_rules": g("Entry rules"), "food_supplies": g("Food / supplies"),
            "accessibility": g("Accessibility & animals"),
            "tags": ["safe_place"], "journey_phases": ["Immediate support"],
            "resource_type": "Direct support", "show_in": "chatbot", "verified": True, "status": "seasonal",
            "eligibility": {"household": None, "gender": None, "min_age": 18, "max_age": None,
                            "veterans_only": False},
            "family_note": "Families with children: call the site to confirm whether children are allowed. For family shelter, call 211.",
            "call_ahead": "Call before you go to check there is space.",
            "source": "GNH CAN warming center flyer, updated 11/3/2026 (https://uwgnh.org/can-resources)",
        }


def main():
    resources, report = build()
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({"built": date.today().isoformat(), "source": XLSX.name,
                               "tags": {v: k for k, v in TAGS.items()}, "resources": resources},
                              indent=2, ensure_ascii=False) + "\n")
    shown = [r for r in resources if r["show_in"] == "chatbot"]
    print(f"Wrote {OUT.relative_to(HERE)}: {len(resources)} entries "
          f"({len(shown)} for the chatbot, {len(resources) - len(shown)} directory only)\n")
    for k, items in report.items():
        if items:
            print(f"{k} ({len(items)}):")
            for i in items:
                print(f"  - {i}")
    # Nothing marked INTERNAL may reach the file.
    if "INTERNAL" in OUT.read_text():
        sys.exit("ERROR: INTERNAL text reached resources.json")


if __name__ == "__main__":
    main()
