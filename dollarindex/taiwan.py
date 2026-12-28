"""Fetch and read the Taiwan dollar's daily close, from Taiwan's central bank. The ECB does not quote it."""
import json
import urllib.request
from bisect import bisect_right

from .ecb import MAX_BYTES

URL = "https://cpx.cbc.gov.tw/api/OpenData/FTDOpenData_Day"
DATE, RATE = "日期", "NTD_USD"


def download(url=URL):
    request = urllib.request.Request(url, headers={"User-Agent": "dollarindex"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("the Taiwan file is unexpectedly large")
    return data.decode("utf-8-sig")


def parse(text):
    """{ISO date: {"TWD": Taiwan dollars per US dollar, as published}}, oldest first."""
    rows = {}
    for row in json.loads(text):
        day, rate = row[DATE].strip(), row[RATE].strip()
        if len(day) != 8 or not day.isdigit():
            raise ValueError(f"the Taiwan file has an unreadable date, {day!r}")
        date = f"{day[:4]}-{day[4:6]}-{day[6:]}"
        if date in rows:
            raise ValueError(f"the Taiwan file repeats {date}")
        if not float(rate) > 0:
            raise ValueError(f"the Taiwan file has a bad rate on {date}")
        rows[date] = {"TWD": rate}
    if not rows:
        raise ValueError("the Taiwan file has no rates")
    return dict(sorted(rows.items()))


def align(rows, dates):
    """The latest close on or before each date. Taipei closes before the ECB sets that day's rates."""
    known, out = list(rows), []
    for date in dates:
        i = bisect_right(known, date)
        out.append(float(rows[known[i - 1]]["TWD"]) if i else None)
    return out
