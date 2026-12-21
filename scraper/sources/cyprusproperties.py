"""Cyprus Properties (cyprusproperties.com.cy): all 1-2 bed apartments to rent in Cyprus, kept by card location."""

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .. import config
from ..common import beds_from, fetch, generic_detail, price_from, to_int

NAME = "Cyprus Properties"
BASE = "https://www.cyprusproperties.com.cy"


def parse_results(html):
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for item in soup.select("div.item"):
        a = item.select_one("a.whole[href]")
        h3 = item.select_one("h3")
        if not a or not h3 or not re.search(r"/property/\d+$", a["href"]):
            continue
        vals = [v.get_text(" ", strip=True) for v in item.select(".specifications .value")]
        nums = [v for v in vals if re.fullmatch(r"\d+", v)]
        size = next((to_int(v) for v in vals if "sqm" in v), None)
        location = next((v for v in vals if not re.fullmatch(r"\d+", v) and "sqm" not in v), "")
        title = h3.get_text(" ", strip=True)
        price = item.select_one(".price")
        out.append({
            "id": "cyprusproperties:" + a["href"].rsplit("/", 1)[-1],
            "source": NAME,
            "url": urljoin(BASE, a["href"]),
            "title": title,
            "type": "Apartment" if re.search(r"apartment|flat|penthouse|studio", title, re.I) else "",
            "location": location + " " + title,
            "beds": int(nums[0]) if nums else beds_from(title),
            "baths": int(nums[1]) if len(nums) > 1 else None,
            "size_m2": size,
            "price_eur": price_from(price.get_text(" ", strip=True).replace("€", "") + "€") if price else None,
            "image": None,
            "snippet": "",
        })
    return out


def search():
    seen = {}
    for page in range(1, 30):
        html = fetch(config.searches("CYPRUSPROPERTIES")[0].format(page=page))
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
