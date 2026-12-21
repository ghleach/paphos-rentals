"""Zyprus: Cyprus portal. Its location search covers a wide radius, so cards are kept only when their own
location names Kato Paphos / Universal / Tombs of the Kings (the general area filter does the rest)."""

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .. import config
from ..common import beds_from, fetch, price_from

NAME = "Zyprus"
BASE = "https://www.zyprus.com"


def parse_results(html):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for art in soup.select("article.node--property[data-node-id]"):
        about = art.get("about") or ""
        link = art.find_parent("a", href=True)
        url = urljoin(BASE, about or (link["href"] if link else ""))
        lines = [l for l in art.get_text("\n", strip=True).splitlines() if l.strip()]
        title = next((l for l in lines if re.search(r"for (rent|sale)", l, re.I)), lines[0] if lines else "")
        price_line = next((l for l in lines if "€" in l), "")
        location = next((l for l in reversed(lines) if l.count(",") >= 1 and "€" not in l), "")
        img = art.select_one("img[src], img[data-src]")
        out.append({
            "id": f"zyprus:{art['data-node-id']}",
            "source": NAME,
            "url": url,
            "title": title,
            "type": re.sub(r"^\d+ Bedroom |\s*For (Rent|Sale)$", "", title, flags=re.I).strip(),
            "location": location or about,
            "beds": beds_from(title) if re.search(r"bed|studio", title, re.I) else beds_from(about),
            "price_eur": price_from(price_line),
            "image": urljoin(BASE, img.get("src") or img.get("data-src")) if img else None,
            "snippet": "",
        })
    return out


def parse_detail(html):
    soup = BeautifulSoup(html, "html.parser")
    desc = soup.select_one(".field--name-body, .field--name-field-description, [class*=description]")
    feats = [x.get_text(" ", strip=True) for x in soup.select("[class*=feature] li, .field--name-field-features .field__item")]
    og = soup.select_one("meta[property='og:image']")
    return {"description": desc.get_text("\n", strip=True) if desc else "", "features": feats, "image": og["content"] if og else None}


def search():
    seen = {}
    for template in config.searches("ZYPRUS"):
        for page in range(0, config.MAX_PAGES):
            html = fetch(template.format(page0=page))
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
