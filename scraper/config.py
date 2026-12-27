"""Search criteria and site settings. Edit this file to change what the daily run looks for."""

# Bedrooms to keep (0 = studio).
BEDROOMS = {1, 2}

# A listing is kept when its location text contains one of these (case-insensitive).
AREA_KEYWORDS = ["kato paphos", "kato pafos", "universal", "tomb of the kings", "tombs of the kings", "tombs kings", "tombs of kings", "tomb of kings"]

# Property types to drop (Graham wants apartments). Matched against the listing's type and title.
EXCLUDE_TYPES = r"villa|bungalow|detached|town ?house|house|office|shop|commercial|building|land|plot|warehouse"

# Rent sanity range in EUR per month. Anything outside is treated as a parse error or not a monthly rent.
MIN_RENT = 300
MAX_RENT = 5000

# Pause between requests to the same site, in seconds.
REQUEST_DELAY = 2.0

# Most detail pages to open per source in one run (keeps a first run with many new listings short).
MAX_DETAILS = 40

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

BUYRENT_SEARCHES = [
    "https://buyrent.com.cy/to-rent/paphos/kato-paphos?page={page}",
    "https://buyrent.com.cy/to-rent/paphos/universal?page={page}",
    "https://buyrent.com.cy/to-rent/paphos/tombs-of-the-kings?page={page}",
]
# Its area filter only works in the browser, so all 1-2 bed apartments to rent are read and filtered by location.
CYPRUSPROPERTIES_SEARCH = ("https://www.cyprusproperties.com.cy/properties?p={page}&category=rent&sort=latest"
                           "&area_1%5B%5D=CY&bedroomsmin=1&bedroomsmax=2&type=apartment")
PROPERTYSHOP_SEARCH = "https://www.thepropertyshoppaphos.com/listing/longrent/?page={page}"
CHRISMICHAEL_SEARCH = "https://chris-michael.com.cy/property-for-rent-in-cyprus/paphos-property/"

# Sites looked at but not scraped, and why. Shown on the dashboard.
SKIPPED_SITES = {
    "bazaraki.com": "Blocks automated visitors with a Cloudflare 'verify you are human' check.",
    "buysellcyprus.com": "Refuses automated requests from GitHub's servers (HTTP 403), so it is turned off. Parser kept in scraper/sources/buysell.py.",
    "spitogatos.gr / spitogatos.com.cy": "Refuses requests from GitHub's servers (HTTP 403).",
    "home.cy": "Its terms forbid scrapers without written permission, and it rate-limits automated visitors.",
    "propercyprus.com": "Same agency and listings as Unique Cyprus Homes, which is searched.",
    "foxrealty.com.cy": "Says automated copying of the site is not permitted (and refuses requests).",
    "remax.com.cy": "Listings only load through JavaScript in a browser, so a plain search can't read them.",
    "realting.com": "Portal whose terms allow copying data only for private use, and this dashboard is public.",
    "flatio.com": "Mid-term rental portal that refuses automated requests.",
    "airbnb.com": "Forbids scraping; the Short stays tab links to a pre-filled search instead.",
    "booking.com": "Forbids scraping; the Short stays tab links to a pre-filled search instead.",
}

# ---- Apartments for sale (python -m scraper.run --sale) ----
# Set to True by run.py for the sale search; sources then read the SALE_ lists below.
SALE = False

# Sale price sanity range in EUR.
MIN_SALE = 30_000
MAX_SALE = 3_000_000

SALE_SEARCHES = {
    "DOM": ["https://dom.com.cy/en/catalog/sale/city-paphos/type-apartment/?page={page}"],
    "INDEX": [
        "https://index.cy/for-sale/paphos/?location2=kato&pg={page}",
        "https://index.cy/for-sale/paphos/?location2=paphos-universal&pg={page}",
    ],
    "ZYPRUS": ["https://www.zyprus.com/search/sale/grid?location=Kato%20Paphos%2C%20Paphos&page={page0}"],
    "BUYRENT": [
        "https://buyrent.com.cy/for-sale/paphos/kato-paphos?page={page}",
        "https://buyrent.com.cy/for-sale/paphos/universal?page={page}",
        "https://buyrent.com.cy/for-sale/paphos/tombs-of-the-kings?page={page}",
    ],
    "CYPRUSPROPERTIES": [("https://www.cyprusproperties.com.cy/properties?p={page}&category=sale&sort=latest"
                          "&area_1%5B%5D=CY&bedroomsmin=1&bedroomsmax=2&type=apartment")],
    "PROPERTYSHOP": ["https://www.thepropertyshoppaphos.com/listing/sale/?page={page}"],
    "CHRISMICHAEL": ["https://chris-michael.com.cy/buy/apartments/paphos/"],
}
RENT_SEARCHES = {
    "DOM": DOM_SEARCHES, "INDEX": INDEX_SEARCHES, "ZYPRUS": ZYPRUS_SEARCHES, "BUYRENT": BUYRENT_SEARCHES,
    "CYPRUSPROPERTIES": [CYPRUSPROPERTIES_SEARCH], "PROPERTYSHOP": [PROPERTYSHOP_SEARCH], "CHRISMICHAEL": [CHRISMICHAEL_SEARCH],
}


def searches(key):
    """Search URL templates for a source, for the current mode (rent or sale)."""
    return (SALE_SEARCHES if SALE else RENT_SEARCHES)[key]
