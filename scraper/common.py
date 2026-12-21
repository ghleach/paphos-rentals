"""Shared helpers: polite HTTP fetching and text classification."""

import re
import time
import urllib.robotparser
from urllib.parse import urlparse

import requests

from . import config

_session = requests.Session()
_session.headers.update({
    "User-Agent": config.USER_AGENT,
    "Accept-Language": "en-GB,en;q=0.9",
})
_robots = {}
_last_hit = {}


def _robots_for(url):
    host = urlparse(url).scheme + "://" + urlparse(url).netloc
    if host not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            r = _session.get(host + "/robots.txt", timeout=20)
            rp.parse(r.text.splitlines() if r.ok else [])
        except requests.RequestException:
            rp.parse([])
        _robots[host] = rp
    return _robots[host]


def fetch(url):
    """GET a page if robots.txt allows it, waiting between hits to the same host.
    Returns HTML text, or None when disallowed or failed."""
    if not _robots_for(url).can_fetch(config.USER_AGENT, url):
        print(f"  robots.txt disallows {url}")
        return None
    host = urlparse(url).netloc
    wait = config.REQUEST_DELAY - (time.time() - _last_hit.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    _last_hit[host] = time.time()
    try:
        r = _session.get(url, timeout=30)
    except requests.RequestException as e:
        print(f"  fetch failed {url}: {e}")
        return None
    if r.status_code != 200:
        print(f"  HTTP {r.status_code} for {url}")
        return None
    return r.text


def to_int(text):
    if text is None:
        return None
    digits = re.sub(r"[^\d]", "", str(text))
    return int(digits) if digits else None


def price_from(text):
    """First euro amount in text ('€1,300 €1,300 /Per Month' -> 1300)."""
    m = re.search(r"€\s*([\d][\d,.]*)", text or "")
    if not m:
        return to_int(text)
    num = m.group(1).rstrip(".,")
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", num):  # European thousands: €250.000
        return to_int(num)
    return to_int(num.split(".")[0])


def area_matches(location):
    loc = (location or "").lower()
    return any(k in loc for k in config.AREA_KEYWORDS)


def area_label(location):
    loc = (location or "").lower()
    if "universal" in loc:
        return "Universal"
    if "kato" in loc or "tomb" in loc:
        return "Kato Paphos"
    return location or ""


def excluded_type(*texts):
    """True when the type/title says it is not an apartment (villa, house, office...)."""
    t = " ".join(x or "" for x in texts).lower()
    if re.search(r"building|office|shop|commercial|warehouse|\bplot\b|\bland\b", t):
        return True
    if re.search(r"apartment|flat|penthouse|studio", t) and not re.search(r"villa|bungalow|detached", t):
        return False
    return bool(re.search(config.EXCLUDE_TYPES, t))


def beds_from(text):
    m = re.search(r"(\d+)[\s-]*(bed|bdr|bedroom)", text or "", re.I)
    if m:
        return int(m.group(1))
    if re.search(r"\bstudio\b", text or "", re.I):
        return 0
    words = {"one": 1, "two": 2, "three": 3, "four": 4}
    m = re.search(r"\b(one|two|three|four)[\s-]*bed", text or "", re.I)
    return words[m.group(1).lower()] if m else None


def lease_from_term(term):
    """Map a structured minimum-term field like '12 Months' or '6 months' to a lease class."""
    n = to_int(term)
    if n is None:
        return None
    if "year" in (term or "").lower():
        n *= 12
    return "long-term" if n >= 12 else "short-term"


_POOL_NONE = re.compile(r"\bno (swimming )?pool\b|\bwithout (a )?pool\b", re.I)
_POOL_PRIVATE = re.compile(r"private (swimming )?pool", re.I)
_POOL_COMMUNAL = re.compile(r"(communal|shared|common|complex)\W+(\w+\W+){0,2}(swimming )?pools?|pools? in the complex|swimming pools? .{0,20}complex", re.I)
_POOL_ANY = re.compile(r"\bpool", re.I)
_COMPLEX = re.compile(r"complex|facilities|residents|gated|development", re.I)


def classify_pool(text):
    """Return 'communal', 'private', 'yes', 'none' or 'unknown' from listing text."""
    if not text:
        return "unknown"
    if _POOL_NONE.search(text):
        return "none"
    if _POOL_COMMUNAL.search(text):
        return "communal"
    if _POOL_PRIVATE.search(text):
        return "private"
    if _POOL_ANY.search(text):
        # A pool mentioned alongside a complex / its facilities is almost always shared.
        return "communal" if _COMPLEX.search(text) else "yes"
    return "none"


_SHORT = re.compile(
    r"short[- ]?term|holiday (let|rental|home)|per night|/ ?night|nightly|weekly rent|per week|"
    r"winter (let|rental)|until (the end of )?(april|may|june|july|august)|"
    r"\b([1-9]|10|11)[- ]months? (only|max|maximum|rental|lease|contract)|maximum (of )?([1-9]|10|11) months",
    re.I,
)
_LONG = re.compile(
    r"long[- ]?term|1[- ]year|one[- ]year|12[- ]months?|annual|yearly|minimum (of )?(12|twelve) months", re.I
)


def classify_lease(text):
    """Return 'long-term', 'short-term' or 'unknown'."""
    if not text:
        return "unknown"
    long_ = bool(_LONG.search(text))
    short = bool(_SHORT.search(text))
    if long_:
        return "long-term"
    if short:
        return "short-term"
    return "unknown"


def generic_detail(html):
    """Fallback detail reader for sites without a structured detail page: the main text and og:image."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style", "noscript", "svg", "header", "footer", "nav", "form"]):
        t.decompose()
    for t in soup.select("[class*=similar], [class*=related], [class*=featured-propert], [class*=recent]"):
        t.decompose()
    main = soup.find("main") or soup.find("article") or soup.body or soup
    text = re.sub(r"\n\s*\n+", "\n", main.get_text("\n", strip=True))
    og = soup.find("meta", attrs={"property": "og:image"})
    return {"description": text[:4000], "image": og["content"] if og and og.get("content") else None}


_WASHER = re.compile(r"washing machine|washer|laundry", re.I)
_KITCHEN = re.compile(r"kitchen|cooker|hob|oven|fridge", re.I)


def classify_facilities(text):
    """Which everyday facilities the listing text mentions."""
    return {"washer": bool(_WASHER.search(text or "")), "kitchen": bool(_KITCHEN.search(text or ""))}
