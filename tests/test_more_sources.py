from scraper.run import wanted
from scraper.sources import buyrent, chrismichael, cyprusproperties, propertyshop
from tests.test_parsers import read


def test_buyrent():
    items = buyrent.parse_results(read("buyrent_results.html"))
    assert len(items) == 3  # the per-night holiday let is kept as a short stay
    office, apt = items[0], items[1]
    night = items[2]
    assert night["price_night"] and night["lease_field"] == "short-term"
    assert night["price_eur"] == round(night["price_night"] * 30) or night["price_eur"] == night["price_night"] * 30
    assert apt["beds"] == 2 and apt["price_eur"] == 1150 and apt["location"].startswith("Kato Paphos")
    assert wanted(apt) and not wanted(office)


def test_cyprusproperties():
    items = cyprusproperties.parse_results(read("cyprop_results.html"))
    assert items[0]["id"] == "cyprusproperties:44151" and items[0]["beds"] == 1 and items[0]["price_eur"] == 1900
    assert not wanted(items[0])  # Aphrodite Hills, not Kato Paphos


def test_propertyshop():
    items = propertyshop.parse_results(read("tps_results.html"))
    assert items[0]["id"] == "propertyshop:RTL519" and items[0]["beds"] == 3 and items[0]["price_eur"] == 1800
    assert "Tombs of Kings" in items[0]["location"]


def test_chrismichael():
    items = chrismichael.parse_results(read("chris_results.html"))
    assert items[0]["beds"] == 1 and items[0]["price_eur"] == 1500 and items[0]["location"].startswith("Emba")
