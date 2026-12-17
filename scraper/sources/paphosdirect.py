"""Paphos Direct: local agency with one long table of long-term rentals (ref, name, village, rent, type, beds)."""

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .. import config
from ..common import fetch, to_int

NAME = "Paphos Direct"
BASE = "http://www.paphosdirect.com/"


def parse_results(html):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for tr in soup.find_all("tr"):
        tds = tr.find_all("td", recursive=False)
        if len(tds) < 8:
            continue
        ref = tds[0].get_text(strip=True)
        if not re.fullmatch(r"LT\d+", ref, re.I):
            continue
        link = tds[1].find("a", href=True)
        name = tds[2].get_text(" ", strip=True)
        img = tds[8].find("a", href=True) if len(tds) > 8 else None
        out.append({
            "id": f"paphosdirect:{ref.upper()}",
            "source": NAME,
            "url": urljoin(BASE, link["href"]) if link else urljoin(BASE, f"fd/rental/{ref.lower()}.html"),
            "title": name,
            "type": tds[6].get_text(" ", strip=True).capitalize(),
            "location": tds[3].get_text(" ", strip=True),
            "beds": to_int(tds[7].get_text()),
            "price_eur": to_int(tds[5].get_text()),
            "image": urljoin(BASE, img["href"]) if img else None,
            "snippet": "",
        })
    return out


def parse_detail(html):
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style"]):
        t.decompose()
    text = soup.get_text("\n", strip=True)
    # The listing text runs from the ref line to the site's footer menu.
    m = re.search(r"Ref No\..*?\n(.*?)\nHome\nView Next Property", text, re.S)
    body = m.group(1) if m else text[:3000]
    feats = [l.lstrip("•· ").strip() for l in body.splitlines() if l.strip().startswith(("•", "·", "-"))]
    return {"description": body.strip(), "features": feats}


def search():
    html = fetch(config.PAPHOSDIRECT_LIST)
    return parse_results(html) if html else []


def details(url):
    html = fetch(url)
    return parse_detail(html) if html else None
