"""Search criteria and site settings. Edit this file to change what the daily run looks for."""

# Bedrooms to keep (0 = studio).
BEDROOMS = {1, 2}

# A listing is kept when its location text contains one of these (case-insensitive).
AREA_KEYWORDS = ["kato paphos", "kato pafos", "universal", "tomb of the kings", "tombs of the kings", "tombs kings"]

# Property types to drop (Graham wants apartments). Matched against the listing's type and title.
EXCLUDE_TYPES = r"villa|bungalow|detached|town ?house|house|office|shop|commercial|building|land|plot|warehouse"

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

INDEX_SEARCHES = [
    "https://index.cy/for-rent/paphos/?location2=kato&pg={page}",
    "https://index.cy/for-rent/paphos/?location2=paphos-universal&pg={page}",
]
ONLINECYPRUS_SEARCHES = [
    "https://www.onlinecyprus.com/index.php?page=search&s_res=AND&cid=568&lang=en&f_area_ex=Kato+Paphos",
    "https://www.onlinecyprus.com/index.php?page=search&s_res=AND&cid=568&lang=en&f_area_ex=Universal+Area",
]
ZYPRUS_SEARCHES = [
    "https://www.zyprus.com/search/rent/grid?location=Kato%20Paphos%2C%20Paphos&page={page0}",
]
PAPHOSDIRECT_LIST = "http://www.paphosdirect.com/longTermRental.html"
UNIQUE_SITEMAP = "https://uniquecyprushomes.com/properties-sitemap.xml"
HOUZEZ_SITES = {
    "Paphos Long Term Property Rentals": "https://paphoslongtermpropertyrentals.com/status/for-rent/page/{page}/",
    "Cyprus101": "https://cyprus101.com/rental-properties/page/{page}/",
}

# Sites looked at but not scraped, and why. Shown on the dashboard.
SKIPPED_SITES = {
    "bazaraki.com": "Blocks automated visitors with a Cloudflare 'verify you are human' check.",
    "buysellcyprus.com": "Refuses automated requests from GitHub's servers (HTTP 403), so it is turned off. Parser kept in scraper/sources/buysell.py.",
    "spitogatos.gr / spitogatos.com.cy": "Refuses requests from GitHub's servers (HTTP 403).",
    "home.cy": "Its terms forbid scrapers without written permission, and it rate-limits automated visitors.",
    "propercyprus.com": "Same agency and listings as Unique Cyprus Homes, which is searched.",
    "airbnb.com": "Monthly holiday stays, not 12-month lets, and Airbnb forbids scraping.",
}
