"""Search criteria and site settings. Edit this file to change what the daily run looks for."""

# Bedrooms to keep (0 = studio).
BEDROOMS = {1, 2}

# A listing is kept when its location text contains one of these (case-insensitive).
AREA_KEYWORDS = ["kato paphos", "kato pafos", "universal"]

# Rent sanity range in EUR per month. Anything outside is treated as a parse error or not a monthly rent.
MIN_RENT = 300
MAX_RENT = 5000

# Pause between requests to the same site, in seconds.
REQUEST_DELAY = 2.0

# Maximum result pages to read per search URL (safety stop).
MAX_PAGES = 10

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)

# Search pages per source. {page} is replaced with the page number.
BUYSELL_SEARCHES = [
    "https://www.buysellcyprus.com/properties-for-rent/type-apartment/location-kato-paphos-paphos/page-{page}",
    "https://www.buysellcyprus.com/properties-for-rent/type-apartment/location-kato-paphos-universal-paphos/page-{page}",
]
DOM_SEARCHES = [
    "https://dom.com.cy/en/catalog/rent/city-paphos/type-apartment/?page={page}",
]

# Sites looked at but not scraped, and why. Shown on the dashboard.
SKIPPED_SITES = {
    "bazaraki.com": "Blocks automated visitors with a Cloudflare 'verify you are human' check.",
    "buysellcyprus.com": "Refuses automated requests from GitHub's servers (HTTP 403), so it is turned off. Parser kept in scraper/sources/buysell.py.",
}
