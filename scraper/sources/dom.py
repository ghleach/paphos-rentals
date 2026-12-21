"""DOM Real Estate (dom.com.cy): large Cyprus agency with its own rental catalogue."""

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .. import config
from ..common import fetch, to_int

NAME = "DOM Real Estate"
BASE = "https://dom.com.cy"


def parse_results(html):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for card in soup.select(".property-card"):
        link = card.select_one("a.card-title-link[href]") or card.select_one("a[href*='/catalog/']")
        if not link:
            continue
        url = urljoin(BASE, link["href"])
        m = re.search(r"/catalog/(?:rent|sale)/(\d+)", url)
        if not m:
            continue
        title_el = card.select_one(".card-title")
        title = title_el.get_text(" ", strip=True) if title_el else link.get("aria-label", "")
        place = card.select_one(".place-text")
        location = place.get_text(" ", strip=True) if place else ""
        specs = {}
        for spec in card.select(".spec"):
            k = spec.select_one(".spec-key")
            v = spec.select_one(".spec-val")
            if k and v:
                specs[k.get_text(strip=True).lower()] = v.get_text("", strip=True)
        beds = to_int(specs.get("bedrooms"))
        if beds is None:
            mb = re.search(r"(\d+)-bedroom", title, re.I)
            beds = int(mb.group(1)) if mb else (0 if "studio" in title.lower() else None)
        price = card.select_one(".price-amount")
        kind = re.sub(r"^(new\s+)?\d+-bedroom\s+|\s+in\s+.*$", "", title, flags=re.I).strip().capitalize()
        out.append({
            "id": f"dom:{m.group(1)}",
            "source": NAME,
            "url": url,
            "title": title,
            "type": kind or "Apartment",
            "location": location,
            "beds": beds,
            "baths": to_int(specs.get("bathrooms")),
            "size_m2": to_int(specs.get("area")),
            "price_eur": to_int(price.get_text()) if price else None,
            "image": None,
            "snippet": "",
        })
    return out


def parse_detail(html):
    soup = BeautifulSoup(html, "html.parser")
    feats, desc = [], ""
    for h in soup.find_all(["h2", "h3"]):
        label = h.get_text(strip=True).lower()
        box = h.find_next_sibling()
        if not box:
            continue
        if label.startswith("additional"):
            feats = [s.get_text(" ", strip=True) for s in box.select("span") if s.get_text(strip=True)]
        elif label.startswith("description"):
            desc = box.get_text("\n", strip=True)
    og = soup.select_one("meta[property='og:image']")
    return {"features": feats, "description": desc, "image": og["content"] if og else None}


def search():
    seen = {}
    for template in config.searches("DOM"):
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
