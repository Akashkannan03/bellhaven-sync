"""Decide which CRM accounts are which website location, and what needs fixing.

Pure functions: data in, proposals out. No network, no writes.
"""
import hashlib
import json
import re
from difflib import SequenceMatcher
import config

STREET = {
    "street": "st", "saint": "st", "road": "rd", "avenue": "ave", "boulevard": "blvd", "drive": "dr",
    "lane": "ln", "pike": "pk", "court": "ct", "place": "pl", "square": "sq", "highway": "hwy",
    "north": "n", "south": "s", "east": "e", "west": "w",
    "northwest": "nw", "northeast": "ne", "southwest": "sw", "southeast": "se",
}
NAME = {"rehabilitation": "rehab", "centre": "center"}
FILLER = {"the", "of", "at", "and"}


# ---------- normalising ----------
def words(s):
    return re.findall(r"[a-z0-9]+", (s or "").lower())

def norm_street(s):
    return " ".join(STREET.get(w, w) for w in words(s))

def norm_name(s):
    s = (s or "").lower().replace("health care", "healthcare")
    return " ".join(NAME.get(w, w) for w in words(s) if w not in FILLER)

def digits(s):
    return re.sub(r"\D", "", s or "")

def name_score(a, b):
    return SequenceMatcher(None, norm_name(a), norm_name(b)).ratio()


# ---------- matching ----------
def compare(loc, acct, contacts):
    """Every signal we have for one location/account pair."""
    return {
        "street": bool(acct["billing_street"]) and norm_street(loc["street"]) == norm_street(acct["billing_street"]),
        "city": (loc["city"].lower(), loc["state"]) == (acct["billing_city"].lower(), acct["billing_state"]),
        "zip": loc["zip"] == acct["billing_zip"],
        "phone": bool(digits(loc["phone"])) and digits(loc["phone"]) == digits(acct["phone"]),
        "administrator": bool(loc["administrator"]) and loc["administrator"] in contacts.get(acct["account_id"], []),
        "name": norm_name(loc["name"]) == norm_name(acct["name"]),
        "name_score": round(name_score(loc["name"], acct["name"]), 2),
    }

def is_match(s):
    """Same building, or same city plus two independent identifiers.

    A similar name is never enough by itself. That is what keeps Amberly Manor (CO),
    New Carlisle (OH) and Union Square Senior Living from being matched by mistake.
    """
    if s["street"] and (s["city"] or s["zip"]):
        return True
    return s["city"] and sum([s["phone"], s["administrator"], s["name"]]) >= 2

def confidence(s):
    backup = sum([s["phone"], s["administrator"], s["name"]])
    return "high" if backup and (s["street"] or backup >= 2) else "medium"

def owes(a):
    """SOP test: revenue history AND outstanding AR."""
    return a["lifetime_revenue"] > 0 and a["outstanding_ar"] > 0

def is_parent(a):
    return a["name"].endswith("(Parent Account)")

def retired(a):
    """Already resolved: replaced after a change of ownership, or a known duplicate."""
    return bool(a["chow_current_account"] or a["duplicate_of_account"])

def rank(a, s):
    """Which account survives when several describe the same facility (higher wins)."""
    parent = a["parent_name"].replace(" (Parent Account)", "")
    acquired = config.ACQUIRED_PARENTS
    return (
        a["status"] != "Inactive",
        a["lifetime_revenue"] > 0,
        s["administrator"] + s["phone"] + s["name"],
        len(acquired) - acquired.index(parent) if parent in acquired else 0,
        s["name_score"],
        a["account_id"],
    )


# ---------- proposals ----------
def make(kind, title, why, *, loc=None, acct=None, changes=None, create=None, link_field=None,
         conf="high", signals=None, related=(), judgment=""):
    ident = {k: v for k, v in (changes or {}).items() if k != "note"}
    raw = json.dumps([kind, loc and loc["slug"], acct and acct["account_id"], ident], sort_keys=True)
    return {
        "key": hashlib.sha256(raw.encode()).hexdigest()[:16],
        "kind": kind, "title": title, "why": why, "confidence": conf, "judgment": judgment,
        "location": loc, "account": acct, "changes": changes or {}, "create": create,
        "link_field": link_field, "signals": signals, "related": list(related),
    }

def add_note(acct, text):
    return f"{acct['note']} | {text}" if acct["note"] else text

def new_account(loc, parent_id, note):
    return {
        "name": loc["name"], "billing_street": loc["street"], "billing_city": loc["city"],
        "billing_state": loc["state"], "billing_zip": loc["zip"], "phone": loc["phone"],
        "care_type": config.CARE_MAP.get(loc["care"][0], loc["care"][0]) if loc["care"] else "",
        "parent_id": parent_id, "status": "Active", "note": note,
    }

def field_fixes(loc, a):
    """Differences that matter. Formatting-only differences are ignored."""
    ch = {}
    if norm_name(loc["name"]) != norm_name(a["name"]):
        ch["name"] = loc["name"]
    if norm_street(loc["street"]) != norm_street(a["billing_street"]):
        ch["billing_street"] = loc["street"]
    if loc["city"].lower() != a["billing_city"].lower():
        ch["billing_city"] = loc["city"]
    if loc["zip"] != a["billing_zip"]:
        ch["billing_zip"] = loc["zip"]
    if a["care_type"] not in [config.CARE_MAP.get(c, c) for c in loc["care"]] and loc["care"]:
        ch["care_type"] = config.CARE_MAP.get(loc["care"][0], loc["care"][0])
    return ch

def duplicate(loser, keeper, loc, signals, conf):
    return make("duplicate", f"{loser['name']} duplicates {keeper['name']}",
                f"Both accounts describe {keeper['billing_street']}, {keeper['billing_city']}. Keep "
                f"{keeper['account_id']}; mark this one Inactive and point it at the keeper.",
                loc=loc, acct=loser, signals=signals, conf=conf, related=[keeper],
                changes={"status": "Inactive", "duplicate_of_account": keeper["account_id"],
                         "note": add_note(loser, f"Duplicate of {keeper['account_id']} ({keeper['name']}), same facility and address.")})

def chow_link(old, new, loc, why, signals=None):
    return make("chow_link", f"{old['name']}: link to its current account", why, loc=loc, acct=old,
                changes={"chow_current_account": new["account_id"]}, signals=signals, related=[new])


def build(locations, accounts, contacts):
    """Return (proposals, clean_matches)."""
    parent = next((a for a in accounts if a["name"] == config.PARENT_NAME), None)
    if not parent:
        raise ValueError(f"Parent account not found: {config.PARENT_NAME}")
    pid = parent["account_id"]
    people = {}
    for c in contacts:
        people.setdefault(c["account_id"], []).append(c["name"])

    live = [a for a in accounts if not is_parent(a) and not retired(a)]
    proposals, clean, claimed = [], [], set()

    for loc in locations:
        sig = {a["account_id"]: compare(loc, a, people) for a in live}
        hits = [a for a in live if is_match(sig[a["account_id"]])]
        claimed |= {a["account_id"] for a in hits}
        order = lambda a: rank(a, sig[a["account_id"]])

        if not hits:
            near = [a for a in live if sig[a["account_id"]]["name_score"] >= 0.85
                    or (sig[a["account_id"]]["city"] and sig[a["account_id"]]["name_score"] >= 0.5)]
            why = "No CRM account shares this address, or this city plus two identifiers."
            if near:
                why += " Similar names were checked and ruled out: they are at different addresses."
            proposals.append(make("create", f"{loc['name']}: no CRM account yet", why, loc=loc, related=near,
                                  create=new_account(loc, pid, f"Created from Bellhaven website listing ({loc['url']}). Offerings: {', '.join(loc['care'])}.")))
            continue

        ours = [a for a in hits if a["parent_id"] == pid]
        keep = max(ours or hits, key=order)
        s = sig[keep["account_id"]]
        conf = confidence(s)
        others = [a for a in hits if a is not keep]
        tie = ("None of these accounts is under Bellhaven or has revenue or contacts. The keeper was picked because "
               "Harborview's whole family joined Bellhaven, while only select Cedar Trail sites did."
               if others and not ours else "")

        if not ours and owes(keep):
            proposals.append(make(
                "chow_create", f"{loc['name']}: change of ownership with open balance",
                f"Now a Bellhaven community, but the account sits under {keep['parent_name'] or 'no parent'} with "
                f"${keep['lifetime_revenue']:,} lifetime revenue and ${keep['outstanding_ar']:,} outstanding AR. SOP: leave it "
                "as is, create a new account under Bellhaven, and set chow_current_account on the old one.",
                loc=loc, acct=keep, signals=s, conf=conf, link_field="chow_current_account",
                create=new_account(loc, pid, f"Change of ownership: prior account {keep['account_id']} is kept for billing.")))
            continue  # any other accounts here are handled next run, once the new account exists

        fixes = field_fixes(loc, keep)
        if keep["status"] == "Inactive":
            fixes["status"] = "Active"
        old_bits = []
        if "name" in fixes:
            old_bits.append(f"Formerly {keep['name']}.")
        if "billing_street" in fixes:
            old_bits.append(f"Previous address on file: {keep['billing_street']}.")

        if not ours:
            old_bits.insert(0, f"Moved from {keep['parent_name'] or 'no parent'} to Bellhaven (listed on website).")
            fixes["parent_id"] = pid
            fixes["note"] = add_note(keep, " ".join(old_bits))
            proposals.append(make(
                "reparent", f"{loc['name']}: move under Bellhaven",
                f"Listed on the Bellhaven site but its parent is {keep['parent_name'] or 'blank'}. Revenue "
                f"${keep['lifetime_revenue']:,}, outstanding AR ${keep['outstanding_ar']:,}, so the SOP allows a direct move.",
                loc=loc, acct=keep, changes=fixes, signals=s, conf=conf, related=others, judgment=tie))
        elif fixes:
            if old_bits:
                fixes["note"] = add_note(keep, " ".join(old_bits))
            judgment = ("The PO Box may be a deliberate billing address. It is saved in the note either way."
                        if words(keep["billing_street"])[:2] == ["po", "box"] else "")
            proposals.append(make("update", f"{loc['name']}: fix {', '.join(k.replace('billing_', '') for k in fixes if k != 'note')}",
                                  "Right facility and right parent, but these details differ from the website.",
                                  loc=loc, acct=keep, changes=fixes, signals=s, conf=conf, judgment=judgment))
        elif words(loc["name"]) != words(keep["name"]):
            proposals.append(make("name_style", f"{loc['name']}: align name spelling",
                                  "Same name written differently. Optional: nothing is broken if this is rejected.",
                                  loc=loc, acct=keep, changes={"name": loc["name"]}, signals=s, conf=conf))
        else:
            clean.append({"location": loc, "account": keep, "signals": s, "confidence": conf})

        for a in others:
            sa = sig[a["account_id"]]
            if a["parent_id"] != pid and owes(a):
                proposals.append(chow_link(a, keep, loc, "Old owner's account still has an open balance, so billing needs it "
                                           "preserved. Link it to the existing Bellhaven account.", sa))
            else:
                proposals.append(duplicate(a, keep, loc, sa, "medium" if tie else "high"))

    # Accounts under Bellhaven that the website no longer lists
    for a in live:
        if a["parent_id"] != pid or a["account_id"] in claimed or a["status"] != "Active":
            continue
        successor = next((b for b in live if b["parent_id"] and b["parent_id"] != pid and b["billing_state"] == a["billing_state"]
                          and b["billing_zip"] == a["billing_zip"]
                          and norm_street(b["billing_street"]) == norm_street(a["billing_street"])), None)
        if successor and owes(a):
            proposals.append(chow_link(a, successor, None,
                f"Not on the Bellhaven website, and {successor['name']} ({successor['parent_name']}) is at the same address, so it "
                f"appears to have been sold. It has ${a['lifetime_revenue']:,} revenue and ${a['outstanding_ar']:,} outstanding AR, so "
                "the SOP says keep it as is and link it. The new owner's account already exists, so none is created."))
        elif successor:
            proposals.append(duplicate(a, successor, None, None, "medium"))
        else:
            proposals.append(make("needs_review", f"{a['name']}: no longer on the website",
                "Under Bellhaven in the CRM but not on the website, and no account shows a new owner. It may be sold or closed. "
                "Flag it for a person and keep the parent, because there is no evidence of where it should go.",
                acct=a, conf="medium", changes={"status": "Needs Review", "note": add_note(a,
                "Not listed on Bellhaven website. Possible sale or closure; confirm current owner before outreach.")}))
    return proposals, clean
