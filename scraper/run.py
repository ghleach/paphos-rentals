"""Daily run: search each source, filter to the criteria, merge with history, write report + dashboard data.

Usage:  python -m scraper.run          (rentals)
        python -m scraper.run --sale   (apartments for sale)
"""

import datetime as dt
import json
import sys
from pathlib import Path

from . import config
from .common import area_label, area_matches, classify_facilities, classify_lease, classify_pool, excluded_type
from .sources import (buyrent, buysell, chrismichael, cyprusproperties, dom, houzez, indexcy, onlinecyprus,
                      paphosdirect, propertyshop, unique, zyprus)

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "listings.json"
DASH_DATA = ROOT / "docs" / "data.js"
REPORTS = ROOT / "reports"

SALE_SOURCES = [dom, indexcy, zyprus, unique, buyrent, cyprusproperties, propertyshop, chrismichael]


def use_sale_mode():
    """Point the run at the for-sale searches and their own data, report and dashboard files."""
    global DATA_FILE, DASH_DATA, REPORTS, SOURCES
    config.SALE = True
    config.MAX_PAGES = 25  # sale searches have many more pages than rentals
    DATA_FILE = ROOT / "data" / "sales.json"
    DASH_DATA = ROOT / "docs" / "sales-data.js"
    REPORTS = ROOT / "reports" / "sales"
    SOURCES = SALE_SOURCES


# buysell is off: the site returns 403 to requests from GitHub Actions. Add it back if that changes.
SOURCES = [dom, indexcy, onlinecyprus, paphosdirect, *houzez.SITES, zyprus, unique,
           buyrent, cyprusproperties, propertyshop, chrismichael]


def load_history():
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text())
    return {"listings": {}, "runs": []}


def wanted(item):
    return (
        item.get("beds") in config.BEDROOMS
        and area_matches(item.get("location"))
        and not excluded_type(item.get("type"), item.get("title"))
        and item.get("price_eur") is not None
        and ((config.MIN_SALE <= item["price_eur"] <= config.MAX_SALE) if config.SALE
             else (config.MIN_RENT <= item["price_eur"] <= config.MAX_RENT))
    )


# Detail pages opened per source per run; the rest are opened on later runs.
DETAIL_BUDGET = {}

KEEP = ("features", "description", "pool", "lease", "baths", "size_m2", "image", "pool_field", "lease_field",
        "washer", "kitchen")


def enrich(item, source, old):
    """Add pool/lease info. Detail pages are only fetched for listings we have not seen before."""
    if old and old.get("detail_fetched"):
        for k in KEEP:
            if item.get(k) in (None, "", []) and old.get(k) not in (None, "", []):
                item[k] = old[k]
        item["detail_fetched"] = True
        if item.get("lease_field"):
            item["lease"] = item["lease_field"]
        if "washer" not in old:
            text = " ".join([item.get("title", ""), " ".join(item.get("features", [])), item.get("description", "")])
            item.update(classify_facilities(text))
        return item
    budget = DETAIL_BUDGET.setdefault(source.NAME, config.MAX_DETAILS)
    det = None
    if not item.get("detail_fetched") and budget > 0:
        DETAIL_BUDGET[source.NAME] = budget - 1
        det = source.details(item["url"])
    if det:
        for k, v in det.items():
            if v not in (None, "", []) and item.get(k) in (None, "", []):
                item[k] = v
        item["detail_fetched"] = True
    text = " ".join([item.get("title", ""), item.get("snippet", ""), " ".join(item.get("features", [])), item.get("description", "")])
    pool = classify_pool(text) if item.get("detail_fetched") or "pool" in text.lower() else "unknown"
    if pool in ("none", "unknown") and item.get("pool_field"):
        pool = item["pool_field"]
    item["pool"] = pool
    item["lease"] = None if config.SALE else item.get("lease_field") or classify_lease(text)
    item.update(classify_facilities(text))
    return item


def main():
    today = dt.date.today().isoformat()
    hist = load_history()
    listings = hist["listings"]
    run = {"date": today, "sources": {}, "new": [], "price_changes": [], "removed": []}
    seen_today = set()
    ok_sources = set()

    for src in SOURCES:
        print(f"Searching {src.NAME}")
        try:
            found = src.search()
        except Exception as e:  # keep other sources running
            print(f"  {src.NAME} failed: {e}")
            run["sources"][src.NAME] = {"status": f"error: {e}", "found": 0, "matched": 0}
            continue
        matches = [i for i in found if wanted(i)]
        print(f"  {len(found)} listings read, {len(matches)} match beds/area/price")
        run["sources"][src.NAME] = {"status": "ok" if found else "no results", "found": len(found), "matched": len(matches)}
        if found:
            ok_sources.add(src.NAME)
        for item in matches:
            old = listings.get(item["id"])
            item = enrich(item, src, old)
            item["area"] = area_label(item["location"])
            seen_today.add(item["id"])
            if old is None:
                item["first_seen"] = today
                item["price_history"] = [{"date": today, "price": item["price_eur"]}]
                run["new"].append(item["id"])
            else:
                item["first_seen"] = old["first_seen"]
                item["price_history"] = old.get("price_history", [])
                if item["price_eur"] != old.get("price_eur"):
                    item["price_history"].append({"date": today, "price": item["price_eur"]})
                    run["price_changes"].append({"id": item["id"], "from": old.get("price_eur"), "to": item["price_eur"]})
            item["last_seen"] = today
            item["active"] = True
            listings[item["id"]] = item

    # Mark listings gone, but only for sources that answered today (a blocked site shouldn't wipe its listings).
    for lid, l in listings.items():
        if l.get("active") and lid not in seen_today and l["source"] in ok_sources:
            l["active"] = False
            l["removed_on"] = today
            run["removed"].append(lid)

    hist["runs"] = (hist.get("runs", []) + [run])[-60:]
    hist["updated"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes")
    hist["skipped_sites"] = config.SKIPPED_SITES
    hist["criteria"] = {
        "bedrooms": sorted(config.BEDROOMS),
        "areas": ["Kato Paphos", "Universal"],
        "pool": "communal pool preferred",
    }
    if config.SALE:
        hist["criteria"]["price"] = f"€{config.MIN_SALE:,} to €{config.MAX_SALE:,}"
    else:
        hist["criteria"]["lease"] = "12 months minimum (short-term lets hidden)"

    DATA_FILE.parent.mkdir(exist_ok=True)
    DATA_FILE.write_text(json.dumps(hist, indent=1, ensure_ascii=False, sort_keys=True))
    var = "SALES_DATA" if config.SALE else "LISTINGS_DATA"
    DASH_DATA.write_text(f"window.{var} = " + json.dumps(hist, ensure_ascii=False) + ";\n")
    write_report(today, hist, run)
    print(f"Done: {len(run['new'])} new, {len(run['price_changes'])} price changes, {len(run['removed'])} removed")


def _row(l):
    pool = {"communal": "Communal", "private": "Private", "yes": "Yes", "none": "No", "unknown": "?"}.get(l.get("pool"), "?")
    lease = "" if config.SALE else f" {l.get('lease') or 'unknown'} |"
    return (f"| {l.get('area','')} | {l.get('beds')} | €{l.get('price_eur'):,} | {pool} |{lease} "
            f"{l.get('first_seen')} | [{l.get('source')}]({l['url']}) |")


def write_report(today, hist, run):
    L = hist["listings"]
    active = [l for l in L.values() if l.get("active") and l.get("lease") != "short-term"]
    active.sort(key=lambda l: (l.get("pool") not in ("communal", "private", "yes"), l.get("price_eur") or 0))
    if config.SALE:
        head = "| Area | Beds | Price | Pool | First seen | Link |\n|---|---|---|---|---|---|"
        lines = [f"# Paphos apartments for sale – {today}", "",
                 "1–2 bed apartments for sale in Kato Paphos / Universal, communal pool preferred.", ""]
    else:
        head = "| Area | Beds | Rent / month | Pool | Lease | First seen | Link |\n|---|---|---|---|---|---|---|"
        lines = [f"# Paphos rentals – {today}", "",
                 "1–2 bed apartments in Kato Paphos / Universal, 12+ month lets, communal pool preferred.", ""]
    for name, s in run["sources"].items():
        lines.append(f"- **{name}**: {s['status']}, {s['found']} read, {s['matched']} matched")
    for site, why in ({} if config.SALE else hist.get("skipped_sites", {})).items():
        lines.append(f"- **{site}**: skipped. {why}")
    lines += ["", f"## New today ({len(run['new'])})", ""]
    new = [L[i] for i in run["new"] if L[i].get("lease") != "short-term"]
    lines += [head] + [_row(l) for l in new] if new else ["None."]
    lines += ["", f"## Price changes ({len(run['price_changes'])})", ""]
    lines += [f"- [{L[c['id']]['title']}]({L[c['id']]['url']}): €{c['from']:,} → €{c['to']:,}" for c in run["price_changes"]] or ["None."]
    lines += ["", f"## No longer listed ({len(run['removed'])})", ""]
    lines += [f"- [{L[i]['title']}]({L[i]['url']}) (€{L[i]['price_eur']:,})" for i in run["removed"]] or ["None."]
    lines += ["", f"## All current matches ({len(active)})", "", head] + [_row(l) for l in active]
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / f"{today}.md").write_text("\n".join(lines) + "\n")
    (REPORTS / "latest.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    if "--sale" in sys.argv[1:]:
        use_sale_mode()
    else:
        from . import fx
        print("Exchange rate")
        fx.update()
    main()
