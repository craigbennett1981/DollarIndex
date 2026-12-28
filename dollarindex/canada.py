"""Fetch and read the Bank of Canada's daily rates: averages over the New York day, 8:00 to 16:00.

The Bank quotes Canadian dollars per unit of each currency, so each is divided into its US dollar rate.
"""
import csv
import io
import urllib.request

from .ecb import MAX_BYTES

FIRST = "2017-05-01"  # the day this method became the only one
URL = f"https://www.bankofcanada.ca/valet/observations/group/FX_RATES_DAILY/csv?start_date={FIRST}"
START = '"OBSERVATIONS"'
DOLLAR = "FXUSDCAD"
# The rupiah is left out: the Bank prints it to two figures, 0.000078, so one step is over 1%.
CURRENCIES = ("AUD", "BRL", "CHF", "CNY", "EUR", "GBP", "HKD", "INR", "JPY", "KRW", "MXN", "MYR", "PLN", "SEK",
              "SGD", "THB", "TRY", "TWD", "ZAR")
COLUMNS = (DOLLAR, *(f"FX{c}CAD" for c in CURRENCIES))


def download(url=URL):
    request = urllib.request.Request(url, headers={"User-Agent": "dollarindex"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("the Canadian file is unexpectedly large")
    return data.decode("utf-8-sig")


def parse(text):
    """{ISO date: {column: Canadian dollars per unit, as published, or "" if none}}, oldest first."""
    if START not in text:
        raise ValueError("the Canadian file is not in the expected format")
    reader = csv.DictReader(io.StringIO(text.split(START, 1)[1].lstrip()))
    lost = {"date", *COLUMNS} - set(reader.fieldnames or ())
    if lost:
        raise ValueError(f"the Canadian file no longer has {', '.join(sorted(lost))}")
    rows = {}
    for row in reader:
        date, day = row["date"], {c: (row[c] or "").strip() for c in COLUMNS}
        if date in rows:
            raise ValueError(f"the Canadian file repeats {date}")
        if any(v and not float(v) > 0 for v in day.values()):
            raise ValueError(f"the Canadian file has a bad rate on {date}")
        if day[DOLLAR]:
            rows[date] = day
    if not rows:
        raise ValueError("the Canadian file has no rates")
    return dict(sorted(rows.items()))


def per_dollar(day, currency):
    """Units per US dollar, or None if the Bank has no rate."""
    if currency == "CAD":
        return float(day[DOLLAR])
    quote = day.get(f"FX{currency}CAD")
    return float(day[DOLLAR]) / float(quote) if quote else None


def splice(dates, values, rows, currency):
    """The Bank's rate where it has one. On other days, its last rate moved by the change in `values` since."""
    out, last = [], None
    for date, value in zip(dates, values):
        rate = per_dollar(rows[date], currency) if date in rows else None
        if rate:
            last = (rate, value)
            out.append(rate)
        else:
            out.append(last[0] * value / last[1] if last else value)
    return out
