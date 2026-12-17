import json

from scraper import common
from scraper.run import wanted
from scraper.sources import houzez, indexcy, onlinecyprus, paphosdirect, unique, zyprus
from tests.test_parsers import read


def test_indexcy():
    items = indexcy.parse_results(read("index_results.html"))
    assert len(items) == 3 and items[0]["id"].startswith("index:")
    assert items[0]["location"] == "Paphos – Universal" and items[0]["beds"] == 2 and items[0]["price_eur"] == 1500
    d = indexcy.parse_detail(read("index_detail.html"))
    assert d["lease_field"] == "long-term" and d["pool_field"] == "none"


def test_onlinecyprus():
    items = onlinecyprus.parse_results(read("online_results.html"))
    assert items[0]["location"] == "Kato Paphos" and items[0]["beds"] == 2 and items[0]["price_eur"] == 1500
    assert items[0]["url"].startswith("https://www.onlinecyprus.com/") and wanted(items[0])
    d = onlinecyprus.parse_detail(read("online_detail.html"))
    assert "Communal pool" in d["description"] and d["location"] == "Chloraka"


def test_paphosdirect():
    items = {i["id"]: i for i in paphosdirect.parse_results(read("pdirect_results.html"))}
    halle = items["paphosdirect:LT477"]
    assert halle["location"] == "Universal" and halle["beds"] == 2 and halle["price_eur"] == 1800
    assert halle["url"].endswith("fd/rental/lt477.html") and wanted(halle)
    assert not wanted(items["paphosdirect:LT384"])  # 5-bed villa


def test_houzez():
    items = {i["id"]: i for i in houzez.parse_results(read("houzez_results.html"), "PLTPR", "pltpr")}
    apt = items["pltpr:25109"]
    assert apt["beds"] == 2 and apt["price_eur"] == 1400 and "Kato Paphos" in apt["location"]
    assert wanted(apt) and not wanted(items["pltpr:22323"])
    c101 = houzez.parse_results(read("houzez_results_c101.html"), "Cyprus101")
    assert all("rented" not in i["snippet"].lower() for i in c101)
    d = houzez.parse_detail(read("houzez_detail.html"))
    assert common.classify_pool(" ".join(d["features"]) + d["description"]) == "communal"
    assert common.classify_lease(d["description"]) == "long-term"


def test_zyprus():
    items = {i["id"]: i for i in zyprus.parse_results(read("zyprus_results.html"))}
    flat = items["zyprus:43257"]
    assert flat["beds"] == 1 and flat["price_eur"] == 1600 and wanted(flat)
    assert not wanted(items["zyprus:42313"]) and not wanted(items["zyprus:41917"])


def test_unique(tmp_path, monkeypatch):
    monkeypatch.setattr(unique, "CACHE", tmp_path / "cache.json")
    pages = {"sitemap": read("unique_sitemap.xml"), "detail": read("unique_detail.html")}
    fetched = []
    def fake_fetch(url):
        fetched.append(url)
        return pages["sitemap"] if url.endswith(".xml") else pages["detail"]
    monkeypatch.setattr(unique, "fetch", fake_fetch)
    items = unique.search()
    assert [i["id"] for i in items] == ["unique:4899", "unique:4898"]  # Tala villa and sale pages skipped by URL
    assert items[0]["beds"] == 2 and items[0]["price_eur"] == 1600 and wanted(items[0])
    first = len(fetched)
    unique.search()
    assert len(fetched) == first + 1  # second run reads only the sitemap
    assert json.loads((tmp_path / "cache.json").read_text())
