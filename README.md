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

| Site | Status |
|---|---|
| [BuySellCyprus](https://www.buysellcyprus.com) | Off: refuses automated requests from GitHub's servers (HTTP 403). Parser is kept for if that changes. |
| [DOM Real Estate](https://dom.com.cy) | Searched. |
| [Bazaraki](https://www.bazaraki.com) | Skipped: shows a Cloudflare "verify you are human" check to automated visitors. |

robots.txt is checked before every request, and requests to each site are spaced 2 seconds apart.
To add a site, copy `scraper/sources/dom.py`, change the parser, and add it to `SOURCES` in `scraper/run.py`.

## Running it yourself

```bash
pip install -r requirements.txt
python -m pytest -q        # parser tests against saved page snippets
python -m scraper.run      # real search; writes data/, reports/ and docs/data.js
```

Open `docs/index.html` in a browser to see the dashboard, or enable GitHub Pages (Settings → Pages → branch `main`,
folder `/docs`). You can also start a run any time from the Actions tab → "Daily rental search" → Run workflow.
