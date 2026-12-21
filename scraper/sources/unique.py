"""Unique Cyprus Homes (same listings as Proper Cyprus). The site's search runs in JavaScript, so listings are
found through its sitemap: rental pages are picked by URL, and each new one is opened once to read its details."""

import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

from .. import config
from ..common import area_matches, beds_from, fetch, price_from, to_int

NAME = "Unique Cyprus Homes"
CACHE = Path(__file__).resolve().parent.parent.parent / "data" / "unique_cache.json"
RENT_URL = re.compile(r"/property/(\d+)/[^/]*(rent|letting)", re.I)
SALE_URL = re.compile(r"/property/(\d+)/(?![^/]*(rent|letting))[^/]*(apartment|flat|penthouse|studio)", re.I)
# Slugs that name a place outside the wanted areas: skip without opening the page.
OTHER_PLACE = re.compile(r"peyia|pegeia|tala|coral-bay|minthis|tsada|chlorak|akamas|polis|kissonerga|emba|"
                         r"empa|konia|mesogi|tremithousa|geroskipou|yeroskipou|kouklia|aphrodite|latchi|"
                         r"limassol|larnaca|nicosia|sea-caves|kathikas|stroumbi|armou|anavargos|mesa-chorio", re.I)


def parse_sitemap(xml):
    return [(m.group(1), m.group(2)) for m in re.finditer(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", xml)]


def parse_detail(html):
    soup = BeautifulSoup(html, "html.parser")
    def txt(sel):
        el = soup.select_one(sel)
        return el.get_text(" ", strip=True) if el else ""
    specs = {}
    for c in soup.select(".estatebud-listing-spec-container"):
        k, v = c.select_one(".estatebud-listing-spec-title"), c.select_one(".estatebud-listing-spec-item-text")
        if k and v:
            specs[k.get_text(strip=True).lower()] = v.get_text(" ", strip=True)
    notes = [n.get_text(" ", strip=True) for n in soup.select(".estatebud-listing-spec-notes-text")]
    desc = soup.select_one("[class*=estatebud-listing-description-text], [class*=estatebud-listing-description-content], .estatebud-listing-description")
    if not desc:
        # Fallback: the long text block after the specs.
        blocks = [d for d in soup.select("[class*=estatebud-listing-description] p, [class*=estatebud-listing-description] div")]
        desc_text = "\n".join(b.get_text(" ", strip=True) for b in blocks)
    else:
        desc_text = desc.get_text("\n", strip=True)
    title = txt(".estatebud-listing-title-name")
    og = soup.select_one("meta[property='og:image']")
    return {
        "title": title,
        "type": txt(".estatebud-listing-category-group-name"),
        "location": txt(".estatebud-listing-location-name"),
        "price_eur": price_from(txt(".estatebud-listing-main-price")),
        "beds": to_int(specs.get("bedrooms")) if specs.get("bedrooms") else beds_from(title),
        "baths": to_int(specs.get("bathrooms")),
        "size_m2": to_int(specs.get("covered")),
        "features": [f"{k.title()}: {v}" for k, v in specs.items()] + notes,
        "description": desc_text,
        "image": og["content"] if og else None,
    }


def _load_cache():
    try:
        return json.loads(CACHE.read_text())
    except (OSError, ValueError):
        return {}


def search():
    xml = fetch(config.UNIQUE_SITEMAP)
    if not xml:
        return []
    cache = _load_cache()
    out = []
    for url, lastmod in parse_sitemap(xml):
        m = (SALE_URL if config.SALE else RENT_URL).search(url)
        if not m or OTHER_PLACE.search(url):
            continue
        hit = cache.get(url)
        if not hit or hit.get("lastmod") != lastmod:
            html = fetch(url)
            if not html:
                continue
            hit = dict(parse_detail(html), lastmod=lastmod)
            cache[url] = hit
        if not area_matches(hit.get("location")):
            continue
        out.append(dict(hit, id=f"unique:{m.group(1)}", source=NAME, url=url, snippet="", detail_fetched=True))
    CACHE.parent.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(cache, indent=1, ensure_ascii=False, sort_keys=True))
    return out


def details(url):
    return None  # search() already read the page
