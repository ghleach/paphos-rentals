from scraper import config
from scraper.common import price_from
from scraper.run import wanted
from scraper.sources import unique


def test_sale_price_range(monkeypatch):
    item = {"beds": 2, "location": "Kato Paphos", "type": "Apartment", "title": "2 bed apartment", "price_eur": 185000}
    assert not wanted(item)  # too dear for a monthly rent
    monkeypatch.setattr(config, "SALE", True)
    assert wanted(item)
    assert config.searches("DOM")[0].startswith("https://dom.com.cy/en/catalog/sale/")


def test_sale_urls():
    assert unique.SALE_URL.search("https://uniquecyprushomes.com/property/3798/for-sale-2-bed-apartment-in-universal-kato-paphos/")
    assert not unique.SALE_URL.search("https://uniquecyprushomes.com/property/12/2-bed-apartment-for-rent-kato-paphos/")


def test_european_thousands():
    assert price_from("€250.000") == 250000 and price_from("€ 1,250,000") == 1250000 and price_from("€1,300.00") == 1300
