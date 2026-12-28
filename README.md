# Bellhaven CRM sync

Compares the Bellhaven website with the CRM every day, queues proposed fixes, and writes a fix only after a person approves it.

## Run it

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env            # then put your CRM token in .env
.venv/bin/python pipeline.py    # scrape, match, queue. Never writes to the CRM.
.venv/bin/python app.py         # review at http://127.0.0.1:5050
```

Tests use a local fake website and CRM: `.venv/bin/python tests/test_all.py`

Daily schedule: see `crontab.example`.

## How it fits together

| File | Job |
|---|---|
| `scraper.py` | Reads every location from the homepage and directory. Stops if the count looks wrong. |
| `matcher.py` | Matches locations to accounts and builds proposals. No network, no writes. |
| `store.py` | SQLite record of proposals and decisions, so decided items never come back. |
| `app.py` | Review screen: evidence, approve, reject. |
| `apply.py` | The only code that writes. Rechecks the account and the billing SOP, then reads the change back. |
| `config.py` | Settings and business rules. |

## Rules

- **Match:** same street plus city or zip; or same city plus two of phone, administrator, name. A similar name alone never matches.
- **Moving an account to Bellhaven:** with revenue and open AR, the old account is left alone, a new one is created and `chow_current_account` links them. Otherwise the parent is changed directly.
- **Several accounts at one address:** keep the one already under Bellhaven, then prefer revenue, matching contact/phone/name, then acquisition history. Others become Inactive with `duplicate_of_account` set.
- **Under Bellhaven but off the website:** link to the new owner's account if one exists at that address, otherwise set Needs Review.
