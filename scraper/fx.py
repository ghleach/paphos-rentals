"""Daily euro exchange rate from the European Central Bank's free reference rates, for the dashboard's currency switch."""

import json
import re
from pathlib import Path

from .common import fetch

ECB_DAILY = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml"
FX_FILE = Path(__file__).resolve().parent.parent / "docs" / "fx.js"


def parse_ecb(xml):
    """Return (date, rates) from the ECB daily XML, rates as {currency: units per euro}."""
    day = re.search(r"time=['\"](\d{4}-\d{2}-\d{2})['\"]", xml or "")
    rates = {c: float(r) for c, r in re.findall(r"currency=['\"]([A-Z]{3})['\"]\s+rate=['\"]([\d.]+)['\"]", xml or "")}
    return (day.group(1) if day else None), rates


def update():
    """Write docs/fx.js with the latest EUR->AUD rate. Keeps the old file if the ECB can't be read."""
    day, rates = parse_ecb(fetch(ECB_DAILY))
    if not rates.get("AUD"):
        print("  ECB rate not available, keeping the previous one")
        return
    FX_FILE.write_text("window.FX = " + json.dumps({"date": day, "AUD": rates["AUD"], "source": "European Central Bank"}) + ";\n")
    print(f"  EUR 1 = AUD {rates['AUD']} ({day})")
