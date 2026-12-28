"""Local review app. Run: python app.py, then open http://127.0.0.1:5050"""
import json
import secrets
from flask import Flask, abort, redirect, render_template, request, url_for
import store
from apply import apply
from crm import CRM

app = Flask(__name__)
CSRF = secrets.token_hex(16)
KINDS = {  # display order and label
    "chow_create": "Change of ownership", "chow_link": "Change of ownership link", "reparent": "Move to Bellhaven",
    "create": "New account", "update": "Fix details", "duplicate": "Duplicate", "needs_review": "Off the website",
    "name_style": "Name spelling (optional)",
}


def page(db, view, **extra):
    """Everything the sidebar needs, plus whatever the page itself shows."""
    run, queue = store.last_run(db), store.listing(db, "pending", "error")
    queue.sort(key=lambda p: (list(KINDS).index(p["kind"]), p["title"]))
    decided = store.listing(db, "approved", "rejected", "applying")
    base = dict(view=view, run=run, kinds=KINDS, csrf=CSRF, queue=queue, decided=decided, kind="",
                counts={k: sum(p["kind"] == k for p in queue) for k in KINDS},
                clean=json.loads(run["clean"]) if run else [])
    return render_template("index.html", **{**base, **extra})


@app.get("/")
def queue():
    done = request.args.get("done", "")
    db = store.connect()
    toast = next((p for p in store.listing(db, "approved", "rejected", "error") if p["key"] == done), None)
    return page(db, "queue", kind=request.args.get("kind", ""), sel=request.args.get("sel", ""), toast=toast)


@app.get("/history")
def history():
    return page(store.connect(), "history")


@app.get("/matched")
def matched():
    return page(store.connect(), "matched")


@app.post("/decide/<key>")
def decide(key):
    if request.form.get("csrf") != CSRF:
        abort(403)
    db, sel = store.connect(), request.form.get("next", "")
    if request.form["action"] == "reject":
        if store.claim(db, key, "rejected"):
            store.finish(db, key, "rejected", reason=request.form.get("reason", ""))
    elif request.form["action"] == "approve":
        p = store.claim(db, key, "applying")
        if p:
            try:
                store.finish(db, key, "approved", result=apply(CRM(), p))
            except Exception as e:  # keep it in the queue with the reason shown
                store.finish(db, key, "error", result=str(e))
                sel = key
    return redirect(url_for("queue", kind=request.form.get("kind", ""), sel=sel, done=key))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050)
