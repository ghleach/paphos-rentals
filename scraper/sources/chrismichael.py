"""Chris Michael Property Group: Paphos rentals page (newest 24). Cards give the area only in their short
description ("located in Kato Paphos ..."), so that text is used as the location."""

import re

from bs4 import BeautifulSoup

from .. import config
from ..common import beds_from, fetch, generic_detail, price_from, to_int

NAME = "Chris Michael"


def parse_results(html):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for w in soup.select(".listing_wrapper[data-modal-link]"):
        url = w["data-modal-link"]
        title = w.get("data-modal-title", "")
        status = w.select_one(".status-wrapper")
        if status and not re.search(r"sale" if config.SALE else r"rent", status.get_text(), re.I):
            continue
        m = re.search(r"-(\d+)/?$", url)
        snippet = w.select_one(".listing_details")
        snippet = snippet.get_text(" ", strip=True) if snippet else ""
        loc = re.search(r"located (?:in|within|on) ([^,.]+(?:, [^,.]+)?)", snippet, re.I)
        beds = w.select_one(".inforoom_unit_type2")
        baths = w.select_one(".infobath_unit_type2")
        size = w.select_one(".infosize_unit_type2")
        price = w.select_one(".listing_unit_price_wrapper")
        out.append({
            "id": f"chrismichael:{m.group(1) if m else url}",
            "source": NAME,
            "url": url,
            "title": title,
            "type": "Apartment" if re.search(r"apartment|flat|penthouse|studio", title, re.I) else title,
            "location": loc.group(1) if loc else "",
            "beds": to_int(beds.get_text()) if beds and to_int(beds.get_text()) is not None else beds_from(title),
            "baths": to_int(baths.get_text()) if baths else None,
            "size_m2": to_int(size.get_text().split(".")[0]) if size else None,
            "price_eur": price_from(price.get_text(" ", strip=True)) if price else None,
            "image": w.get("data-main-modal"),
            "snippet": re.sub(r"^\d+\s*", "", snippet),
        })
    return out


def search():
    html = fetch(config.searches("CHRISMICHAEL")[0])
    return parse_results(html) if html else []


def details(url):
    html = fetch(url)
    return generic_detail(html) if html else None
