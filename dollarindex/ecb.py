"""Fetch and read the European Central Bank's euro reference rates."""
import csv
import io
import os
import urllib.request
import zipfile
from bisect import bisect_right

from .calc import Rates

URL = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
MAX_BYTES = 20_000_000


def download(url=URL):
    request = urllib.request.Request(url, headers={"User-Agent": "dollarindex"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("the ECB file is unexpectedly large")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        info = archive.getinfo("eurofxref-hist.csv")
        if info.file_size > MAX_BYTES:
            raise ValueError("the ECB file is unexpectedly large")
        return archive.read(info).decode("utf-8")


def parse(text):
    """{date: {currency: units per euro, as the ECB's own text}}, oldest first."""
    rows = {}
    for row in csv.DictReader(io.StringIO(text)):
        date = row.pop("Date").strip()
        if date in rows:
            raise ValueError(f"the ECB file repeats {date}")
        rows[date] = {c: v.strip() for c, v in row.items() if c and v and v.strip() not in ("", "N/A")}
    if not rows:
        raise ValueError("the ECB file has no rates")
    return dict(sorted(rows.items()))


def per_dollar(rows, currencies):
    """Convert euro rates to units per US dollar. The euro itself is 1 / (dollars per euro)."""
    dates = [d for d in rows if "USD" in rows[d]]
    table = {}
    for currency in currencies:
        values = []
        for date in dates:
            quote = "1" if currency == "EUR" else rows[date].get(currency)
            values.append(float(quote) / float(rows[date]["USD"]) if quote else None)
        table[currency] = values
    return Rates(dates, table)


def align(rows, dates, per_dollar):
    """Another source's latest rate on or before each date, never a later one."""
    known, out = list(rows), []
    for date in dates:
        i = bisect_right(known, date)
        out.append(per_dollar(rows[known[i - 1]]) if i else None)
    return out


def compare(old, new, source="ECB"):
    """Check a new file against the stored one. Returns the list of revised values."""
    if old:
        if max(new) < max(old):
            raise ValueError(f"the {source} file goes back to {max(new)}; we already have {max(old)}")
        lost = sorted(set(old) - set(new))
        if lost:
            raise ValueError(f"the {source} file is missing {len(lost)} dates we have, such as {lost[0]}")
    revised = []
    for date, values in old.items():
        for currency in sorted(set(values) | set(new[date])):
            before, now = values.get(currency), new[date].get(currency)
            if (float(before) if before else None) != (float(now) if now else None):
                revised.append((date, currency, before or "", now or ""))
    return revised


def write_atomic(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8", newline="") as file:
        file.write(text)
    os.replace(temporary, path)
