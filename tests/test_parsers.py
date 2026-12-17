from pathlib import Path

from scraper.common import classify_lease, classify_pool
from scraper.run import wanted
from scraper.sources import buysell, dom

FX = Path(__file__).parent / "fixtures"


def read(name):
    return (FX / name).read_text()


def test_buysell_results():
    items = buysell.parse_results(read("buysell_results.html"))
    assert [i["id"] for i in items] == ["buysell:9731717", "buysell:9587058", "buysell:9675879"]
    assert items[0]["beds"] == 3 and items[0]["price_eur"] == 1650
    assert items[1]["location"] == "Kato Paphos Universal"
    assert items[0]["image"].endswith("a.jpg")
    assert [wanted(i) for i in items] == [False, True, True]
    assert classify_pool(items[1]["snippet"]) == "communal"


def test_buysell_detail():
    d = buysell.parse_detail(read("buysell_detail.html"))
    assert "Communal swimming pool" in d["features"]
    assert d["baths"] == 2
    assert classify_lease(d["description"]) == "long-term"


def test_dom_results():
    items = dom.parse_results(read("dom_results.html"))
    assert [i["id"] for i in items] == ["dom:250381", "dom:249948", "dom:250030"]
    assert items[1]["beds"] == 2 and items[1]["price_eur"] == 1250 and items[1]["size_m2"] == 100
    assert items[1]["url"] == "https://dom.com.cy/en/catalog/rent/249948/"
    assert [wanted(i) for i in items] == [False, True, False]


def test_dom_detail():
    d = dom.parse_detail(read("dom_detail.html"))
    assert d["features"] == ["Sauna", "Parking"]
    assert classify_pool(d["description"]) == "communal"
    assert classify_lease(d["description"]) == "long-term"


def test_classifiers():
    assert classify_pool("Private pool and garden") == "private"
    assert classify_pool("Shared swimming pool") == "communal"
    assert classify_pool("Nice flat near the sea") == "none"
    assert classify_pool("") == "unknown"
    assert classify_lease("Short term rental, per night") == "short-term"
    assert classify_lease("Available until May") == "short-term"
    assert classify_lease("Minimum 12 months contract") == "long-term"
    assert classify_lease("Lovely flat") == "unknown"
