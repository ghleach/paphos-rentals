"""Agency sites built on the Houzez WordPress theme: Paphos Long Term Property Rentals and Cyprus101."""

import re

from bs4 import BeautifulSoup

from .. import config
from ..common import beds_from, fetch, price_from, to_int


def parse_results(html, name, key=None):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for card in soup.select(".item-listing-wrap[data-hz-id]"):
        link = card.select_one(".item-title a[href]")
        if not link:
            continue
        labels = " ".join(l.get_text(" ", strip=True) for l in card.select(".labels-wrap .label, .label-status, .hz-label"))
        if re.search(r"\brented\b|\blet\b|\bsold\b", labels, re.I):
            continue
        title = link.get_text(" ", strip=True)
        addr = card.select_one(".item-address")
        typ = card.select_one(".h-type")
        beds = card.select_one(".h-beds")
        baths = card.select_one(".h-baths")
        area = card.select_one(".h-area")
        price = card.select_one(".item-price .price, .item-price")
        price_txt = card.select_one(".item-price").get_text(" ", strip=True) if card.select_one(".item-price") else ""
        img = re.search(r'"image":"([^"]+)"', card.get("data-images", ""))
        location = " ".join(filter(None, [addr.get_text(" ", strip=True) if addr else "", title]))
        out.append({
            "id": f"{key or re.sub(r'[^a-z0-9]+', '', name.lower())}:{card['data-hz-id']}",
            "source": name,
            "url": link["href"],
            "title": title,
            "type": typ.get_text(" ", strip=True) if typ else "",
            "location": location,
            "beds": to_int(beds.get_text()) if beds else beds_from(title),
            "baths": to_int(baths.get_text()) if baths else None,
            "size_m2": to_int(area.get_text()) if area else None,
            "price_eur": price_from(price_txt) if price_txt else None,
            "per_week": bool(re.search(r"week|night", price_txt, re.I)),
            "image": img.group(1).replace("\\/", "/") if img else None,
            "snippet": labels,
        })
    return out


def parse_detail(html):
    soup = BeautifulSoup(html, "html.parser")
    desc = soup.select_one("#property-description-wrap, .property-description-wrap")
    feats = [x.get_text(" ", strip=True) for x in soup.select("#property-features-wrap li, .property-features-wrap li")]
    det = [re.sub(r"\s+", " ", x.get_text(" ", strip=True)) for x in soup.select("#property-detail-wrap li, .property-detail-wrap li")]
    addr = " ".join(x.get_text(" ", strip=True) for x in soup.select("#property-address-wrap li, .property-address-wrap li"))
    og = soup.select_one("meta[property='og:image']")
    return {
        "description": desc.get_text("\n", strip=True).removeprefix("Description").strip() if desc else "",
        "features": feats + det,
        "address": addr,
        "image": og["content"] if og else None,
    }


class Site:
    def __init__(self, name, template):
        self.NAME = name
        self.template = template
        self.key = {"Paphos Long Term Property Rentals": "pltpr"}.get(name, re.sub(r"[^a-z0-9]+", "", name.lower()))

    def search(self):
        seen = {}
        for page in range(1, config.MAX_PAGES + 1):
            html = fetch(self.template.format(page=page))
            if not html:
                break
            new = [i for i in parse_results(html, self.NAME, self.key) if i["id"] not in seen]
            for i in new:
                seen[i["id"]] = i
            if not new:
                break
        out = []
        for i in seen.values():
            if i.pop("per_week") and i.get("price_eur"):
                i["price_night"] = round(i["price_eur"] / 7)
                i["price_eur"] = i["price_night"] * 30
                i["lease_field"] = "short-term"
            out.append(i)
        return out

    def details(self, url):
        html = fetch(url)
        return parse_detail(html) if html else None


SITES = [Site(name, tpl) for name, tpl in config.HOUZEZ_SITES.items()]
