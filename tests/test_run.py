import json

from scraper import run
from scraper.sources import buysell, dom
from tests.test_parsers import read


def test_full_run(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "DATA_FILE", tmp_path / "data" / "listings.json")
    monkeypatch.setattr(run, "DASH_DATA", tmp_path / "data.js")
    monkeypatch.setattr(run, "REPORTS", tmp_path / "reports")
    monkeypatch.setattr(run, "SOURCES", [buysell, dom])
    monkeypatch.setattr(buysell, "search", lambda: buysell.parse_results(read("buysell_results.html")))
    monkeypatch.setattr(buysell, "details", lambda url: buysell.parse_detail(read("buysell_detail.html")))
    monkeypatch.setattr(dom, "search", lambda: dom.parse_results(read("dom_results.html")))
    monkeypatch.setattr(dom, "details", lambda url: dom.parse_detail(read("dom_detail.html")))
    run.main()
    data = json.loads((tmp_path / "data" / "listings.json").read_text())
    assert set(data["listings"]) == {"buysell:9587058", "buysell:9675879", "dom:249948"}
    assert all(l["pool"] == "communal" for l in data["listings"].values())
    assert data["runs"][-1]["new"]
    # Second run: one listing gone, one price change.
    monkeypatch.setattr(dom, "search", lambda: [dict(i, price_eur=1200) for i in dom.parse_results(read("dom_results.html"))])
    monkeypatch.setattr(buysell, "search", lambda: buysell.parse_results(read("buysell_results.html"))[:2])
    run.main()
    data = json.loads((tmp_path / "data" / "listings.json").read_text())
    last = data["runs"][-1]
    assert last["removed"] == ["buysell:9675879"]
    assert last["price_changes"][0]["to"] == 1200
    assert (tmp_path / "reports" / "latest.md").read_text().startswith("# Paphos rentals")
