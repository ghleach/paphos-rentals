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


def area_matches(location):
    loc = (location or "").lower()
    return any(k in loc for k in config.AREA_KEYWORDS)


def area_label(location):
    loc = (location or "").lower()
    if "universal" in loc:
        return "Universal"
    if "kato" in loc:
        return "Kato Paphos"
    return location or ""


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
