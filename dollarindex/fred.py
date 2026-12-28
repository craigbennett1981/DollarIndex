"""Series from FRED, and weekly averages of daily values."""
import csv
import datetime
import io
import urllib.request
from math import fsum

URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id="
BROAD, VIX = "DTWEXBGS", "VIXCLS"  # the Fed's broad dollar index; expected US share-price swings
ADVANCED, EMERGING = "DTWEXAFEGS", "DTWEXEMEGS"  # the Fed's two parts of that index


def download(url):
    """FRED never answers a client name it does not know, so this keeps Python's own."""
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read()


def parse(text):
    rows = list(csv.reader(io.StringIO(text)))
    return {d: float(v) for d, v in rows[1:] if v not in ("", ".")}


def weekly_average(daily):
    """Mean daily value by week, keyed by its Monday. Drops a part week at either end."""
    groups = {}
    for date, value in daily.items():
        day = datetime.date.fromisoformat(date)
        groups.setdefault((day - datetime.timedelta(days=day.weekday())).isoformat(), []).append(value)
    keys = sorted(groups)
    if min(daily) != keys[0]:
        keys = keys[1:]
    if datetime.date.fromisoformat(max(daily)).weekday() < 4:
        keys = keys[:-1]
    return {k: fsum(groups[k]) / len(groups[k]) for k in keys}


def weeks(date, count):
    return (datetime.date.fromisoformat(date) + datetime.timedelta(days=7 * count)).isoformat()


def differences(series, move):
    """Plain change from the period before, where `move(date, k)` shifts a date by k periods."""
    return {d: v - series[move(d, -1)] for d, v in series.items() if move(d, -1) in series}
