"""Fetch and read the Vietnamese dong's daily rate, from Norway's central bank. The ECB does not quote it.

Norges Bank publishes kroner per 100 dong and kroner per US dollar, both read at the ECB's fixing time.
Dividing the second by the first gives dong per dollar.
"""
import csv
import io
import urllib.request

from .ecb import MAX_BYTES

FIRST = "2021-01-04"
URL = f"https://data.norges-bank.no/api/data/EXR/B.USD+VND.NOK.SP?format=csv&startPeriod={FIRST}&locale=en"
UNITS = {"USD": "0", "VND": "2"}  # powers of ten: the dong is quoted per 100
COLUMNS = {"USD": "NOK_per_USD", "VND": "NOK_per_100_VND"}


def download(url=URL):
    request = urllib.request.Request(url, headers={"User-Agent": "dollarindex"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("the Norwegian file is unexpectedly large")
    return data.decode("utf-8-sig")


def parse(text):
    """{ISO date: {column: kroner, as published}} for days with both rates, oldest first."""
    rows = {}
    for row in csv.DictReader(io.StringIO(text), delimiter=";"):
        currency, date, rate = (row.get(k) for k in ("BASE_CUR", "TIME_PERIOD", "OBS_VALUE"))
        if currency not in UNITS or row.get("QUOTE_CUR") != "NOK" or row.get("UNIT_MULT") != UNITS[currency]:
            raise ValueError("the Norwegian file is not in the expected format")
        day = rows.setdefault(date, {})
        if COLUMNS[currency] in day:
            raise ValueError(f"the Norwegian file repeats {date}")
        if not float(rate) > 0:
            raise ValueError(f"the Norwegian file has a bad rate on {date}")
        day[COLUMNS[currency]] = rate
    rows = {date: day for date, day in rows.items() if len(day) == len(UNITS)}
    if not rows:
        raise ValueError("the Norwegian file has no rates")
    return dict(sorted(rows.items()))


def per_dollar(day):
    return 100 * float(day["NOK_per_USD"]) / float(day["NOK_per_100_VND"])
