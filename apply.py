"""The only place that writes to the CRM. Called only when a reviewer clicks Approve."""
from matcher import norm_street, owes

GUARD = ["name", "parent_id", "status", "lifetime_revenue", "outstanding_ar",
         "duplicate_of_account", "chow_current_account"]


def apply(crm, p):
    old = p["account"]
    if old:
        live = crm.account(old["account_id"])
        moved = [f for f in GUARD if live[f] != old[f]]
        if moved:
            raise RuntimeError(f"Account changed since this was proposed ({', '.join(moved)}). Re-run the pipeline.")
        # SOP safety net, whatever the matcher said
        if "parent_id" in p["changes"] and owes(live):
            raise RuntimeError("Blocked by SOP: account has revenue history and outstanding AR, so its parent must not change.")

    if p["create"]:
        new_id = create_once(crm, p["create"])
        if p["link_field"]:
            crm.update(old["account_id"], {p["link_field"]: new_id})
            check(crm, old["account_id"], {p["link_field"]: new_id})
            return f"Created {new_id}; set {p['link_field']} on {old['account_id']}"
        return f"Created {new_id}"

    crm.update(old["account_id"], p["changes"])
    check(crm, old["account_id"], p["changes"])
    return f"Updated {old['account_id']}: {', '.join(p['changes'])}"


def create_once(crm, fields):
    """Reuse the account if an earlier attempt created it and then failed."""
    for a in crm.accounts(parent_id=fields["parent_id"]):
        if a["name"] == fields["name"] and norm_street(a["billing_street"]) == norm_street(fields["billing_street"]):
            return a["account_id"]
    new_id = crm.create(fields)["account_id"]
    check(crm, new_id, fields)
    return new_id


def check(crm, account_id, fields):
    """Read back, so 'approved' means the change really landed."""
    live = crm.account(account_id)
    bad = [k for k, v in fields.items() if live.get(k) != v]
    if bad:
        raise RuntimeError(f"CRM did not save {', '.join(bad)} on {account_id}")
