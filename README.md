# Paphos rentals

A daily search for long-term rentals in Paphos, Cyprus:

- 1 or 2 bedroom apartments
- Kato Paphos or Universal
- 12-month minimum lease (listings that read as short-term or holiday lets are hidden by default)
- Communal pool preferred: listings with a pool are sorted first, others are still shown and marked

## How it works

| Part | Where |
|---|---|
| Search criteria and site list | `scraper/config.py` |
| One parser per website | `scraper/sources/` |
| Daily run (search, filter, compare with yesterday) | `scraper/run.py` |
| All listings ever seen, with first-seen date and price history | `data/listings.json` |
| Daily report | `reports/YYYY-MM-DD.md` (`reports/latest.md` is the newest) |
| Dashboard | `docs/index.html` (reads `docs/data.js`) |
| Schedule | `.github/workflows/daily.yml`, 20:00 UTC = 7 am Melbourne (6 am in AEST winter) |

Each run reads the search pages, keeps 1–2 bed listings in Kato Paphos / Universal, opens each new listing once to
read its features and description, and works out:

- **pool**: communal, private, yes, none listed, or unknown (from the listing text)
- **lease**: long-term, short-term or unknown (from the listing text)

It then records new listings, price changes and listings that have disappeared, and commits the report and data.

## Sites

| Site | Status | How it is searched |
|---|---|---|
| [DOM Real Estate](https://dom.com.cy) | Searched | Paphos apartments for rent, filtered by area |
| [INDEX.cy](https://index.cy/for-rent/paphos/) | Searched | Its Kato Paphos and Universal area searches; detail pages give pool and minimum term |
| [OnlineCyprus](https://www.onlinecyprus.com/paphos_long_term_rentals-b568_0-en.html) | Searched | Its Kato Paphos and Universal Area searches |
| [Paphos Direct](https://paphosdirect.com/longTermRental.html) | Searched | Its long-term rentals table (some entries show old availability dates) |
| [Paphos Long Term Property Rentals](https://paphoslongtermpropertyrentals.com/) | Searched | "For rent" listings, filtered by area |
| [Cyprus101](https://cyprus101.com/rental-properties/) | Searched | Rental listings, skipping ones marked rented |
| [Zyprus](https://www.zyprus.com) | Searched | Kato Paphos search, keeping only cards located in Kato Paphos / Universal |
| [Unique Cyprus Homes](https://uniquecyprushomes.com/long-term-rentals-paphos/) | Searched | Rental pages from its sitemap; each is opened once and cached in `data/unique_cache.json` |
| [BuyRent](https://buyrent.com.cy/to-rent/paphos) | Searched | Its Kato Paphos, Universal and Tombs of the Kings pages (per-night lets dropped) |
| [Cyprus Properties](https://www.cyprusproperties.com.cy/rent/search) | Searched | All 1–2 bed apartments to rent (its area filter only works in a browser), kept by location |
| [The Property Shop Paphos](https://www.thepropertyshoppaphos.com/listing/longrent/) | Searched | Long-term rentals list |
| [Chris Michael](https://chris-michael.com.cy/property-for-rent-in-cyprus/paphos-property/) | Searched | Newest Paphos rentals; area taken from each card's description |
| [Proper Cyprus](https://propercyprus.com/properties-for-rent/) | Not needed | Same agency and listings as Unique Cyprus Homes |
| [BuySellCyprus](https://www.buysellcyprus.com) | Off | Refuses automated requests from GitHub's servers (HTTP 403). Parser kept in case that changes |
| [Bazaraki](https://www.bazaraki.com) | Skipped | Cloudflare "verify you are human" check |
| [Spitogatos](https://www.spitogatos.gr/en/to_rent-homes/paphos) | Skipped | Refuses requests from GitHub's servers (HTTP 403) |
| [Fox Realty](https://foxrealty.com.cy) | Skipped | Says automated copying is not permitted |
| [RE/MAX Cyprus](https://www.remax.com.cy) | Skipped | Listings only load through JavaScript |
| [home.cy](https://home.cy) | Skipped | Terms forbid scrapers without written permission |
| [Realting](https://realting.com/) | Skipped | Terms allow copying data only for private use, and this dashboard is public |
| [Flatio](https://www.flatio.com/) | Skipped | Refuses automated requests |
| [Airbnb](https://www.airbnb.com.au/) | Live search link | Terms forbid scraping and there is no open API, so the dashboard's Short stays tab opens a pre-filled search instead |
| [Booking.com](https://www.booking.com/) | Live search link | Same: terms forbid scraping and the API is for approved partners only |

Only apartments are kept (villas, houses, bungalows, townhouses and commercial property are dropped; see
`EXCLUDE_TYPES` in `scraper/config.py`). Tombs of the Kings counts as Kato Paphos.

robots.txt is checked before every request, and requests to each site are spaced 2 seconds apart.
To add a site, copy one of the files in `scraper/sources/`, change the parser, and add it to `SOURCES` in `scraper/run.py`.

## Running it yourself

```bash
pip install -r requirements.txt
python -m pytest -q        # parser tests against saved page snippets
python -m scraper.run      # real search; writes data/, reports/ and docs/data.js
```

Open `docs/index.html` in a browser to see the dashboard, or enable GitHub Pages (Settings → Pages → branch `main`,
folder `/docs`). You can also start a run any time from the Actions tab → "Daily rental search" → Run workflow.

## Short stays (1–3 months)

The dashboard's **Short stays** tab (`#short`) takes a check-in date and a number of nights (default 28) and shows:

- Live Airbnb and Booking.com searches for Kato Paphos and Universal, pre-filled with the dates, entire place / apartment,
  bedrooms, kitchen, washing machine (Airbnb only) and an optional pool filter. Those sites show the total for the stay.
- Nightly and weekly lets found by the daily search on the agency sites (BuyRent, Cyprus101 and others), with
  total = nightly rate × nights. Kitchen and washing machine tags are read from listing text.

Short lets stay out of the long-term view and the daily report.

## Apartments for sale

`python -m scraper.run --sale` runs the same daily search for 1–2 bed apartments **for sale** in Kato Paphos and Universal
(€30,000 to €3,000,000). It reads the sale searches in `SALE_SEARCHES` in `scraper/config.py` from DOM, INDEX.cy, Zyprus,
Unique Cyprus Homes, BuyRent, Cyprus Properties, The Property Shop Paphos and Chris Michael, and writes
`data/sales.json`, `reports/sales/` and `docs/sales-data.js`, shown on the dashboard's **For sale** tab (`#sale`).
