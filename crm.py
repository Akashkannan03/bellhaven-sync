"""Thin client for the CRM API."""
import requests
import config


class CRM:
    def __init__(self):
        if not config.CRM_TOKEN:
            raise SystemExit("CRM_TOKEN is not set. Copy .env.example to .env and add it.")
        self.s = requests.Session()
        self.s.headers["Authorization"] = f"Bearer {config.CRM_TOKEN}"
        self.api = config.BASE_URL + "/api/v1"

    def _call(self, method, path, **kw):
        r = self.s.request(method, self.api + path, timeout=30, **kw)
        if not r.ok:
            raise RuntimeError(f"{method} {path} -> {r.status_code}: {r.text[:300]}")
        body = r.json()
        # Single records may or may not be wrapped in {"data": {...}}
        if isinstance(body, dict) and isinstance(body.get("data"), dict):
            return body["data"]
        return body

    def _all(self, path, **params):
        rows, page = [], 1
        while True:
            body = self._call("GET", path, params={**params, "page": page})
            rows += body["data"]
            if len(rows) >= body["total"]:
                return rows
            if not body["data"]:
                raise RuntimeError(f"{path}: got {len(rows)} of {body['total']} rows")
            page += 1

    def accounts(self, **params):
        return self._all("/accounts", **params)

    def contacts(self):
        return self._all("/contacts")

    def account(self, account_id):
        return self._call("GET", f"/accounts/{account_id}")

    def create(self, fields):
        return self._call("POST", "/accounts", json=fields)

    def update(self, account_id, fields):
        return self._call("PATCH", f"/accounts/{account_id}", json=fields)
