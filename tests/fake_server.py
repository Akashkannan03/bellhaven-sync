"""Local stand-in for the website and CRM, so tests never touch the real sandbox."""
import html, re
from flask import Flask, jsonify, request
import fixture as fx

def slug(n): return re.sub(r"[^a-z0-9]+", "-", n.lower().replace("&", "")).strip("-")

def make_app():
    app = Flask("fake"); app.writes = []; app.fail_patch = False
    sites = [l.split(";") for l in fx.SITE.splitlines()]
    app.sites, db = {slug(s[0]): s for s in sites}, {a["account_id"]: a for a in fx.accounts()}
    app.db = db
    full = lambda a: {**a, "parent_name": db[a["parent_id"]]["name"] if a["parent_id"] else ""}
    card = lambda s: f'<div class="card"><h3><a href="/communities/{s}">x</a></h3></div>'
    @app.get("/")
    def home(): return f'<p>serve 35 communities and growing</p><a href="/communities">d</a>{card("bellhaven-meadows-of-findlay")}'
    @app.get("/communities")
    def directory():
        s = [x for x in app.sites if x != "bellhaven-meadows-of-findlay"]; p = int(request.args.get("page", 1))
        return f"<p>Page {p} of 3 · {len(s)} communities listed</p>" + "".join(map(card, s[(p-1)*16:p*16]))
    @app.get("/communities/<s>")
    def detail(s):
        n, st, c, care, adm, ph = app.sites[s]
        b = "".join(f'<span class="badge">{html.escape(fx.CODES[k])}</span>' for k in care.split("|"))
        return (f'<h1>{html.escape(n)}</h1><dl class="detail"><dt>Address</dt><dd>{st}<br>{c}</dd><dt>Care Offerings</dt><dd>{b}</dd>'
                f'<dt>Administrator</dt><dd>{adm}</dd><dt>Phone</dt><dd>{ph}</dd></dl>')
    def page(rows):
        p = int(request.args.get("page", 1)); return jsonify(data=rows[(p-1)*50:p*50], page=p, page_size=50, total=len(rows))
    @app.get("/api/v1/accounts")
    def accts():
        q = request.args.get("parent_id"); return page([full(a) for a in db.values() if not q or a["parent_id"] == q])
    @app.get("/api/v1/contacts")
    def contacts(): return page([{"account_id": k, "name": v} for k, v in fx.CONTACTS.items()])
    @app.get("/api/v1/accounts/<i>")
    def one(i): return jsonify(full(db[i]))
    @app.post("/api/v1/accounts")
    def post():
        i = f"NEW{len(db):04d}"; blank = {**{k: "" for k in fx.accounts()[0]}, "lifetime_revenue": 0, "outstanding_ar": 0}
        db[i] = {**blank, **request.json, "account_id": i}; app.writes.append(("POST", i, request.json)); return jsonify(full(db[i])), 201
    @app.patch("/api/v1/accounts/<i>")
    def patch(i):
        if app.fail_patch: return jsonify(detail="boom"), 500
        db[i].update(request.json); app.writes.append(("PATCH", i, request.json)); return jsonify(full(db[i]))
    return app
