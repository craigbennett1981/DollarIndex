"""The TradingView indicator holds our weights and works out our index. Rules: "Does the TradingView indicator..." in the spec."""
import datetime
import re
import unittest
from bisect import bisect_right
from math import exp, log

from dollarindex import __main__ as cli
from dollarindex import tradingview


def numbers(text):
    return [float(x) for x in text.split(",")]


def days(text):
    return [datetime.date(*map(int, d)).isoformat() for d in re.findall(r'timestamp\("UTC", (\d+), (\d+), (\d+), 0, 0\)', text)]


class Indicator(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = cli.outputs()
        cls.text = text = cls.files[tradingview.FILE]
        cls.rates = cli.before(cli.load_rates(cli.load_schedules()), cli.BASE_DATE)
        cls.series = {r["date"]: float(r["dollar"]) for r in cli.csv.DictReader(cli.io.StringIO(cls.files["data/series.csv"]))}
        cls.codes = re.findall(r'"(\w+)"', re.search(r"codes = array.from\((.*)\)", text)[1])
        cls.weights = {y: numbers(w) for y, w in re.findall(r"^    (\d{4}) => array.from\((.*)\)", text, re.M)}
        reviews = re.search(r"int review = (.*)", text)[1]
        cls.begins = sorted(zip(days(reviews), re.findall(r"\? (\d{4})", reviews)))
        cls.first = reviews[-4:]
        cls.starts = dict(zip(days(re.search(r"starts = (.*)", text)[1]), numbers(re.search(r"values = array.from\((.*)\)", text)[1])))

    def test_the_weights_are_the_published_ones(self):
        published = {}
        for row in cli.csv.DictReader(cli.io.StringIO(self.files["data/weights.csv"])):
            if row["series"] == "dollar":
                published.setdefault(row["effective"], {})[row["currency"]] = float(row["weight_percent"])
        for effective, held in published.items():
            self.assertEqual({c: w for c, w in zip(self.codes, self.weights[effective[:4]]) if w}, held)
        self.assertEqual([d for d, _ in self.begins], sorted(published)[1:])
        self.assertEqual({d[:4] for d in published}, set(self.weights))

    def test_every_currency_is_asked_for_once_and_the_right_way_round(self):
        asked = re.findall(r'^     (-?)move\("(\w{6})"\)', self.text, re.M)
        self.assertEqual([p.replace("USD", "") for _, p in asked], self.codes)
        for minus, pair in asked:
            self.assertEqual(bool(minus), pair.endswith("USD"))
        self.assertLessEqual(len(asked), 40)  # TradingView's limit on requests

    def replay(self, start):
        """The indicator's steps, on our rates."""
        dates, index = self.rates.dates, self.starts[start]
        out = {start: index}
        for t in range(dates.index(start) + 1, len(dates)):
            k = bisect_right([d for d, _ in self.begins], dates[t])
            held = self.weights[self.begins[k - 1][1] if k else self.first]
            index *= exp(sum(w * log(self.rates.table[c][t] / self.rates.table[c][t - 1]) for c, w in zip(self.codes, held) if w) / 100)
            out[dates[t]] = index
        return out

    def test_it_works_out_our_index_from_every_start(self):
        for start in self.starts:
            found = self.replay(start)
            self.assertLess(max(abs(v - self.series[d]) for d, v in found.items()), 0.01, start)
        self.assertEqual(min(self.starts), min(self.series))
        self.assertEqual(len(self.starts), len(self.weights))

    def test_no_web_address_which_tradingview_forbids(self):
        self.assertNotRegex(self.text, r"https?:|www\.|\.com|\.io")
