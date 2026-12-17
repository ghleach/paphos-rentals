"""OnlineCyprus: Paphos long-term rentals, searched by area (Kato Paphos, Universal Area)."""

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .. import config
from ..common import beds_from, fetch, to_int

NAME = "OnlineCyprus"
BASE = "https://www.onlinecyprus.com/"


def parse_results(html):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for a in soup.select("a.cy-single-property[href]"):
        url = urljoin(BASE, a["href"])
        m = re.search(r"-o(\d+)\.html", url)
        if not m:
            continue
        title_el = a.find("h2")
        title = title_el.get_text(" ", strip=True) if title_el else ""
        details = [li.get_text(" ", strip=True).lstrip(": ").strip() for li in a.select(".extra-details-s li")]
        location = details[0] if details else ""
        price = a.select_one(".cy-prop-price")
        img = a.select_one("img[src]")
        excerpt = a.select_one(".text-excerpt")
        status = a.select_one(".cy-single-stats")
        out.append({
            "id": f"onlinecyprus:{m.group(1)}",
            "source": NAME,
            "url": url,
            "title": title,
            "type": "Apartment" if re.search(r"apartment|flat|penthouse", title, re.I) else "",
            "location": location,
            "beds": to_int(details[1]) if len(details) > 1 and to_int(details[1]) is not None else beds_from(title),
            "baths": to_int(details[2]) if len(details) > 2 else None,
            "price_eur": to_int(price.get_text()) if price else None,
            "image": img["src"] if img else None,
            "snippet": excerpt.get_text(" ", strip=True) if excerpt else "",
        })
    return out


def parse_detail(html):
    soup = BeautifulSoup(html, "html.parser")
    fields = {}
    for li in soup.select(".dt-details-list li"):
        k, v = li.find("strong"), li.find("span")
        if k and v:
            fields[k.get_text(strip=True).rstrip(":").lower()] = v.get_text(" ", strip=True)
    # Description sits between the "Description" heading and the "Details" block.
    text = "\n" + soup.get_text("\n", strip=True) + "\n"
    m = re.search(r"\nDescription\n(.*?)\nDetails\n", text, re.S)
    return {
        "features": [f"{k.title()}: {v}" for k, v in fields.items() if v],
        "description": m.group(1).strip() if m else "",
        "type": fields.get("property type") or None,
        "location": fields.get("area") or None,
    }


def search():
    seen = {}
    # Area searches return every match on one page.
    for url in config.ONLINECYPRUS_SEARCHES:
        html = fetch(url)
        for i in parse_results(html) if html else []:
            seen.setdefault(i["id"], i)
    return list(seen.values())


def details(url):
    html = fetch(url)
    return parse_detail(html) if html else None
