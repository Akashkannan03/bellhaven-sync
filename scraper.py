"""Pull every Bellhaven location from the website.

The directory is paginated AND incomplete: Findlay is linked only from the
homepage. So we collect links from the homepage and every directory page.
"""
import re
import requests
from bs4 import BeautifulSoup
import config

LINK = re.compile(r"^/communities/([a-z0-9-]+)/?$")


class ScrapeError(Exception):
    pass


def _soup(session, path):
    r = session.get(config.BASE_URL + path, timeout=30)
    r.raise_for_status()
    return BeautifulSoup(r.text, "html.parser")


def _slugs(soup):
    return {m.group(1) for a in soup.select("a[href]") if (m := LINK.match(a["href"]))}


def parse_detail(slug, soup):
    f = {dt.get_text(strip=True): dt.find_next_sibling("dd") for dt in soup.select("dl.detail dt")}
    try:
        lines = [s.strip() for s in f["Address"].stripped_strings]
        city, state, zip_ = re.match(r"(.+), ([A-Z]{2}) (\d{5})", lines[-1]).groups()
        return {
            "slug": slug,
            "name": soup.h1.get_text(strip=True),
            "street": " ".join(lines[:-1]),
            "city": city, "state": state, "zip": zip_,
            "care": [b.get_text(strip=True) for b in f["Care Offerings"].select(".badge")],
            "administrator": f["Administrator"].get_text(strip=True) if "Administrator" in f else "",
            "phone": f["Phone"].get_text(strip=True) if "Phone" in f else "",
            "url": f"{config.BASE_URL}/communities/{slug}",
        }
    except (KeyError, AttributeError, IndexError) as e:
        raise ScrapeError(f"Page layout changed on /communities/{slug}: {e!r}")


def scrape():
    """Return (locations, warnings). Raises ScrapeError if the scrape looks incomplete."""
    s, warnings = requests.Session(), []
    home = _soup(s, "/")
    first = _soup(s, "/communities")
    m = re.search(r"Page \d+ of (\d+)\D+(\d+) communities listed", first.get_text(" "))
    if not m:
        raise ScrapeError("Could not read the directory's page count")
    pages, listed = int(m.group(1)), int(m.group(2))

    directory = _slugs(first)
    for p in range(2, pages + 1):
        directory |= _slugs(_soup(s, f"/communities?page={p}"))
    if len(directory) != listed:
        raise ScrapeError(f"Directory says {listed} communities but {len(directory)} were found")

    extra = _slugs(home) - directory
    if extra:
        warnings.append(f"On the homepage but missing from the directory: {', '.join(sorted(extra))}")
    slugs = directory | extra
    claim = re.search(r"(\d+) communities", home.get_text(" "))
    if claim and int(claim.group(1)) != len(slugs):
        warnings.append(f"Homepage claims {claim.group(1)} communities, scraper found {len(slugs)}")
    return [parse_detail(x, _soup(s, f"/communities/{x}")) for x in sorted(slugs)], warnings
