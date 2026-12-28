"""Daily job: scrape, match, queue proposals. Never writes to the CRM."""
import sys
from collections import Counter
import config, matcher, scraper, store
from crm import CRM


def run():
    db, crm = store.connect(), CRM()
    locations, warnings = scraper.scrape()
    last = store.last_run(db)
    if last and len(locations) < last["locations"] * config.MIN_SHARE_OF_LAST_RUN:
        raise scraper.ScrapeError(f"Only {len(locations)} locations, last run had {last['locations']}. Nothing queued.")
    accounts, contacts = crm.accounts(), crm.contacts()
    proposals, clean = matcher.build(locations, accounts, contacts)
    new = store.sync(db, proposals, locations, accounts, clean, warnings)

    print(f"{len(locations)} locations, {len(accounts)} accounts, {len(clean)} already correct")
    for w in warnings:
        print("  note:", w)
    for kind, n in sorted(Counter(p["kind"] for p in proposals).items()):
        print(f"  {kind:<13}{n}")
    print(f"{new} new proposals, {len(store.listing(db, 'pending', 'error'))} waiting for review")


if __name__ == "__main__":
    try:
        run()
    except scraper.ScrapeError as e:
        sys.exit(f"STOPPED: {e}")
