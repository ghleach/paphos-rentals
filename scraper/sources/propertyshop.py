"""The Property Shop Paphos: local agency with a small long-term rentals list."""

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .. import config
from ..common import beds_from, fetch, generic_detail, price_from, to_int

NAME = "The Property Shop Paphos"
BASE = "https://www.thepropertyshoppaphos.com"


def parse_results(html):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for row in soup.select(".listing-row-item"):
        a = row.select_one("a.property-title[href]")
        if not a:
            continue
        status = row.select_one(".availability-tag")
        if status and not re.search(r"available", status.get_text(), re.I):
            continue
        title = a.get_text(" ", strip=True)
        m = re.search(r"\(([A-Z]{2,4}\d+)\)", title) or re.search(r"-([a-z]{2,4}\d+)/?$", a["href"], re.I)
        info = [p.get_text(" ", strip=True) for p in row.select(".info-line")]
        price = row.select_one("h4")
        img = row.select_one("img[src]")
        out.append({
            "id": f"propertyshop:{(m.group(1) if m else a['href']).upper()}",
            "source": NAME,
            "url": urljoin(BASE, a["href"]),
            "title": title,
            "type": "Apartment" if re.search(r"apartment|flat|penthouse|studio", title, re.I) else title.split(":")[-1],
            "location": title.split(":")[0] + " " + title,
            "beds": beds_from(" ".join(info)) if info else beds_from(title),
            "baths": next((to_int(i) for i in info if "bath" in i.lower()), None),
            "price_eur": price_from(price.get_text()) if price else None,
            "image": urljoin(BASE, img["src"]) if img else None,
            "snippet": "" if config.SALE else "Long term rental",
        })
    return out


def search():
    seen = {}
    for page in range(1, config.MAX_PAGES + 1):
        html = fetch(config.searches("PROPERTYSHOP")[0].format(page=page))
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
    return generic_detail(html) if html else None
