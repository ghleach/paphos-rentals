"""BuyRent.com.cy: Cyprus portal with landing pages per area (Kato Paphos, Universal, Tombs of the Kings)."""

import json
import re

from bs4 import BeautifulSoup

from .. import config
from ..common import fetch, generic_detail, price_from, to_int

NAME = "BuyRent"


def parse_results(html):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for card in soup.select("article.card[data-url]"):
        url = card["data-url"]
        m = re.search(r"-br-(\d+)", url)
        price_el = card.select_one(".price")
        price_txt = price_el.get_text(" ", strip=True) if price_el else ""
        price = price_from(price_txt)
        nightly = None
        if price and re.search(r"night|day", price_txt, re.I):
            nightly = price
        elif price and re.search(r"week", price_txt, re.I):
            nightly = round(price / 7)
        kind = card.select_one(".t-head")
        kind = kind.get_text(" ", strip=True) if kind else ""
        loc = card.select_one(".loc-t")
        facts = [f.get_text(" ", strip=True) for f in card.select(".facts span")]
        nums = [f for f in facts if re.fullmatch(r"\d+", f)]
        size = next((to_int(f) for f in facts if "m²" in f), None)
        beds = 0 if kind.lower() == "studio" else (int(nums[0]) if nums else None)
        try:
            imgs = json.loads(card.select_one(".card-media").get("data-images", "[]"))
        except (ValueError, AttributeError):
            imgs = []
        out.append({
            "id": f"buyrent:{m.group(1) if m else url}",
            "source": NAME,
            "url": url,
            "title": f"{kind} in {loc.get_text(' ', strip=True) if loc else ''}",
            "type": kind,
            "location": loc.get_text(" ", strip=True) if loc else "",
            "beds": beds,
            "baths": int(nums[1]) if len(nums) > 1 else None,
            "size_m2": size,
            "price_eur": nightly * 30 if nightly else price,
            "price_night": nightly,
            "lease_field": "short-term" if nightly else None,
            "image": imgs[0] if imgs else None,
            "snippet": " ".join(t.get_text(" ", strip=True) for t in card.select(".meta-row .tag")),
        })
    return out


def search():
    seen = {}
    for template in config.searches("BUYRENT"):
        for page in range(1, config.MAX_PAGES + 1):
            html = fetch(template.format(page=page))
            if not html:
                break
            new = [i for i in parse_results(html) if i["id"] not in seen]
            for i in new:
                seen[i["id"]] = i
            if not new or "page=" + str(page + 1) not in html:
                break
    return list(seen.values())


def details(url):
    html = fetch(url)
    return generic_detail(html) if html else None
