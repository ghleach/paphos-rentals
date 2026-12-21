from scraper.fx import parse_ecb

XML = """<Cube><Cube time='2026-12-18'><Cube currency='USD' rate='1.0412'/><Cube currency='AUD' rate='1.6523'/></Cube></Cube>"""


def test_parse_ecb():
    day, rates = parse_ecb(XML)
    assert day == "2026-12-18" and rates["AUD"] == 1.6523 and rates["USD"] == 1.0412
