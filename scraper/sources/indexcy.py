"""INDEX.cy: Cyprus property portal. Its search filters by area, and detail pages give pool and minimum term."""

import re

from bs4 import BeautifulSoup

from .. import config
from ..common import beds_from, fetch, lease_from_term, to_int

NAME = "INDEX.cy"


def parse_results(html):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for card in soup.select("article.lv2-lcard[data-id]"):
        link = card.select_one("a.lv2-lcard-title[href]")
        if not link:
            continue
        title = link.get_text(" ", strip=True)
        price = card.select_one(".lv2-price-row strong")
        facts = {s.get("title", "").lower(): s.get_text(strip=True) for s in card.select(".lv2-lcard-facts span[title]")}
        img = card.select_one(".lv2-lcard-media img[src]")
        excerpt = card.select_one(".sv2-excerpt")
        m = re.search(r"for (?:rent|sale) in (.+)$", title, re.I)
        out.append({
            "id": f"index:{card['data-id']}",
            "source": NAME,
            "url": link["href"].split("?")[0],
            "title": title,
            "type": "Apartment" if "apartment" in title.lower() else title.split(" for ")[0],
            "location": m.group(1) if m else "",
            "beds": to_int(facts.get("bedrooms")) if facts.get("bedrooms") else beds_from(title),
            "baths": to_int(facts.get("bathrooms")),
            "size_m2": to_int(facts.get("covered area")),
            "price_eur": to_int(price.contents[0]) if price and price.contents else None,
            "image": img["src"] if img else None,
            "snippet": excerpt.get_text(" ", strip=True) if excerpt else "",
        })
    return out


def parse_detail(html):
    soup = BeautifulSoup(html, "html.parser")
    fields = {}
    for row in soup.select("dl.lv2-details > div"):
        dt, dd = row.find("dt"), row.find("dd")
        if dt and dd:
            fields[dt.get_text(strip=True).lower()] = dd.get_text(" ", strip=True)
    desc = soup.select_one(".lv2-desc-body")
    og = soup.select_one("meta[property='og:image']")
    pool = fields.get("pool", "").lower()
    return {
        "features": [f"{k.title()}: {v}" for k, v in fields.items() if k not in ("reference",)],
        "description": desc.get_text("\n", strip=True) if desc else "",
        "image": og["content"] if og else None,
        "pool_field": "yes" if pool.startswith("yes") or "communal" in pool or "shared" in pool else ("none" if pool == "no" else None),
        "lease_field": lease_from_term(fields.get("minimum rent term")),
    }


def search():
    seen = {}
    for template in config.searches("INDEX"):
        for page in range(1, config.MAX_PAGES + 1):
            html = fetch(template.format(page=page))
            if not html:
                break
            new = [i for i in parse_results(html) if i["id"] not in seen]
            for i in new:
                seen[i["id"]] = i
            if not new:
                break
    return list(seen.values())


def details(url):
    html = fetch(url)
    return parse_detail(html) if html else None
