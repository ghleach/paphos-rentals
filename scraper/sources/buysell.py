"""BuySellCyprus.com: Cyprus' largest agent listing network."""

import re

from bs4 import BeautifulSoup

from .. import config
from ..common import fetch, to_int

NAME = "BuySellCyprus"


def parse_results(html):
    """Parse one results page into partial listings."""
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for card in soup.select("section.listing-simple"):
        link = card.select_one("h2.listing_title_search_results a[href]")
        if not link:
            continue
        url = link["href"].split("?")[0]
        title = link.get_text(" ", strip=True)
        ref = card.select_one("input[id^=listing-reference]")
        ref = ref["value"] if ref else (re.search(r"-(\d+)\.html", url) or [None, url])[1]
        price_in = card.select_one("input[id^=listing-price]")
        price_el = card.select_one(".bs-listing-info-price-base")
        price = to_int(price_in["value"]) if price_in else (to_int(price_el.get_text()) if price_el else None)
        loc_el = card.select_one(".bs-card-text")
        location = loc_el.get_text(" ", strip=True) if loc_el else ""
        m = re.search(r"(\d+)\s*Bedroom", title, re.I)
        beds = int(m.group(1)) if m else (0 if "studio" in title.lower() else None)
        kind = re.sub(r"^\d+\s*Bedroom\s*|\s*to rent$", "", title, flags=re.I).strip()
        img = card.select_one("img[data-src]")
        snippet = card.select_one("[itemprop=description], .bs-card-description, .listing-description") or card
        out.append({
            "id": f"buysell:{ref}",
            "source": NAME,
            "url": url,
            "title": title,
            "type": kind,
            "location": location,
            "beds": beds,
            "price_eur": price,
            "image": img["data-src"] if img else None,
            "snippet": snippet.get_text(" ", strip=True)[:400] if snippet else "",
        })
    return out


def parse_detail(html):
    """Return (features list, description text) from a listing page."""
    soup = BeautifulSoup(html, "html.parser")
    feats = [li.get_text(" ", strip=True) for li in soup.select(".bs-listing-info-features-list li")]
    desc_el = soup.select_one("[itemprop=description], .bs-listing-info-description-main .description-text")
    desc = desc_el.get_text("\n", strip=True) if desc_el else ""
    baths = next((to_int(f) for f in feats if f.lower().startswith("bathrooms")), None)
    size = None
    for f in feats:
        m = re.search(r"(\d+)\s*m(²|2|q)", f)
        if m and re.search(r"covered|area|internal|size", f, re.I):
            size = int(m.group(1))
            break
    return {"features": feats, "description": desc, "baths": baths, "size_m2": size}


def search():
    seen = {}
    for template in config.BUYSELL_SEARCHES:
        for page in range(1, config.MAX_PAGES + 1):
            html = fetch(template.format(page=page))
            if not html:
                break
            items = parse_results(html)
            new = [i for i in items if i["id"] not in seen]
            for i in new:
                seen[i["id"]] = i
            if not new:
                break
    return list(seen.values())


def details(url):
    html = fetch(url)
    return parse_detail(html) if html else None
