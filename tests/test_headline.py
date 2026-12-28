"""The headline index: September reviews, the rates of Taiwan and Vietnam, and the Fed tracking measures."""
import contextlib
import copy
import io
import json
import os
import tempfile
import unittest
from math import exp, fsum

from dollarindex import __main__ as cli
from dollarindex import ecb, headline, norway, taiwan


def row(date, rate):
    return {"日期": date, "NTD_USD": rate}


class Weights(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = cli.load_inputs()
        cls.schedule = headline.schedule(cls.inputs)

    def test_by_hand(self):
        goods = lambda i, ix, e, ex: {"imports": i, "imports_excluded": ix, "exports": e, "exports_excluded": ex}
        inputs = {"goods": {(2009, "canada"): goods(100, 30, 80, 10), (2009, "taiwan"): goods(20, 0, 15, 5),
                            (2009, "germany"): goods(50, 0, 50, 0), (2009, "estonia"): goods(500, 0, 500, 0)},
                  "services": {(2009, "canada"): {"imports": 5, "exports": 5}, (2009, "taiwan"): {"imports": 10, "exports": 10}}}
        # Canada 150, Taiwan 50, euro 100. Estonia joined the euro in 2011, after the 2010 review.
        got = headline.schedule(inputs)
        self.assertEqual(got.starts, ["2010-09-01"])
        for name, want in {"CAD": 1 / 2, "TWD": 1 / 6, "EUR": 1 / 3}.items():
            self.assertAlmostEqual(got.steps[0][1][name], want)

    def test_3_weights_total_100_percent(self):
        self.assertEqual([d[:7] for d in self.schedule.starts], [f"{y}-09" for y in range(2010, 2027)])
        for _, held in self.schedule.steps:
            self.assertAlmostEqual(fsum(held.values()), 1)

    def test_members_match_the_spec(self):
        steps = dict((d[:4], set(w)) for d, w in self.schedule.steps)
        self.assertEqual(len(steps["2026"]), 24)
        self.assertEqual([y for y in steps if "ZAR" in steps[y]], [str(y) for y in range(2012, 2018)])
        self.assertEqual([y for y in steps if "PLN" in steps[y]], ["2025", "2026"])
        self.assertEqual([y for y in steps if "VND" in steps[y]], [str(y) for y in range(2021, 2027)])
        self.assertTrue(all("TWD" in s for s in steps.values()))
        now = self.schedule.steps[-1][1]
        for name, want in {"EUR": 21.8, "MXN": 14.7, "CAD": 11.8, "CNY": 7.8, "TWD": 4.4, "VND": 3.4}.items():
            self.assertAlmostEqual(100 * now[name], want, delta=0.051)

    def test_7_later_data_cannot_change_a_review(self):
        changed = copy.deepcopy(self.inputs)
        for name in ("goods", "services"):
            for (year, _), values in changed[name].items():
                if year >= 2018:
                    values.update({c: v * 3 + 1000 for c, v in values.items()})
        after = headline.schedule(changed)
        for (date, old), (_, new) in zip(self.schedule.steps, after.steps):
            (self.assertEqual if date < "2019" else self.assertNotEqual)(old, new)


class Taiwan(unittest.TestCase):
    def test_reads_and_aligns(self):
        rows = taiwan.parse(json.dumps([row("20260105", "31.6"), row("20260102", "31.5")]))
        self.assertEqual(list(rows), ["2026-01-02", "2026-01-05"])
        # Before the first close: none. Then the latest close on or before each day, never a later one.
        self.assertEqual(ecb.align(rows, ["2026-01-01", "2026-01-02", "2026-01-03", "2026-01-05", "2026-01-06"], taiwan.per_dollar),
                         [None, 31.5, 31.5, 31.6, 31.6])

    def test_rejects_bad_files(self):
        for rows in ([], [row("2026-1-2", "31")], [row("20260102", "0")], [row("20260102", "31")] * 2):
            with self.subTest(rows), self.assertRaises(ValueError):
                taiwan.parse(json.dumps(rows))

    def test_fetch_survives_an_outage_and_logs_revisions(self):
        def outage():
            raise OSError("unreachable")
        old = cli.ROOT
        with tempfile.TemporaryDirectory() as cli.ROOT, contextlib.redirect_stderr(io.StringIO()) as said:
            try:
                self.assertTrue(cli.fetch_other("TWD", lambda: json.dumps([row("20260102", "31.5")]), "2026-01-06"))
                self.assertFalse(cli.fetch_other("TWD", outage, "2026-01-06"))
                self.assertIn("carried forward", said.getvalue())
                self.assertTrue(cli.fetch_other("TWD", lambda: json.dumps([row("20260102", "31.7")]), "2026-01-06"))
                self.assertEqual(cli.load_other("TWD"), {"2026-01-02": {"TWD": "31.7"}})
                self.assertEqual(len(cli.table(cli.path("taiwan", "revisions.csv"))), 1)
                with self.assertRaisesRegex(ValueError, "future"):
                    cli.fetch_other("TWD", lambda: json.dumps([row("20270102", "31")]), "2026-01-06")
            finally:
                cli.ROOT = old


def norwegian(*rows):
    return "BASE_CUR;QUOTE_CUR;UNIT_MULT;TIME_PERIOD;OBS_VALUE\n" + "".join(";".join(r) + "\n" for r in rows)


class Norway(unittest.TestCase):
    USD, VND = ("USD", "NOK", "0"), ("VND", "NOK", "2")

    def test_reads_and_converts(self):
        rows = norway.parse(norwegian((*self.USD, "2026-01-05", "10.2"), (*self.USD, "2026-01-02", "10"),
                                      (*self.USD, "2026-01-06", "10"), (*self.VND, "2026-01-02", "0.04"), (*self.VND, "2026-01-05", "0.0408")))
        self.assertEqual(list(rows), ["2026-01-02", "2026-01-05"])  # a day without both rates is left out
        self.assertAlmostEqual(norway.per_dollar(rows["2026-01-02"]), 25000)

    def test_rejects_bad_files(self):
        good = (*self.USD, "2026-01-02", "10")
        for rows in ([], [good], [good, good], [good, ("VND", "NOK", "0", "2026-01-02", "0.04")],
                     [good, (*self.VND, "2026-01-02", "0")], [("EUR", "NOK", "0", "2026-01-02", "11")]):
            with self.subTest(rows), self.assertRaises(ValueError):
                norway.parse(norwegian(*rows))
        with self.assertRaises(ValueError):
            norway.parse("<html>busy</html>\n<p>later</p>\n")

    def test_a_late_rate_is_logged_as_the_reason(self):
        first = [(*self.USD, "2026-01-02", "10"), (*self.VND, "2026-01-02", "0.04")]
        late = [(*self.USD, "2026-01-05", "10"), (*self.VND, "2026-01-05", "0.041")]
        later = [(*self.USD, "2026-01-06", "10"), (*self.VND, "2026-01-06", "0.041")]
        old = cli.ROOT
        with tempfile.TemporaryDirectory() as cli.ROOT, contextlib.redirect_stderr(io.StringIO()):
            try:
                self.assertTrue(cli.fetch_other("VND", lambda: norwegian(*first), "2026-01-05"))
                self.assertIsNone(cli.source_revised("2026-01-05"))
                ecb.write_atomic(cli.published("data/series.csv"), "date,dollar\n2026-01-02,100\n2026-01-05,101\n")
                self.assertTrue(cli.fetch_other("VND", lambda: norwegian(*first, *late), "2026-01-05"))
                self.assertEqual(cli.source_revised("2026-01-05"), "Norway's central bank published a rate late")
                self.assertTrue(cli.fetch_other("VND", lambda: norwegian(*first, *late, *later), "2026-01-06"))
                self.assertIsNone(cli.source_revised("2026-01-06"))  # a new day is not a revision
            finally:
                cli.ROOT = old


class Tracking(unittest.TestCase):
    def test_measures(self):
        days = [f"{d:04d}" for d in range(600)]
        fed = {d: 100 * exp(0.0004 * i + 0.01 * ((i * 7919) % 13 - 6) / 6) for i, d in enumerate(days)}
        same = headline.tracking(fed, fed)
        self.assertTrue(all(headline.passes(m, v) for m, v in same.items()), same)
        flipped = headline.tracking({d: 1e4 / v for d, v in fed.items()}, fed)
        self.assertFalse(any(headline.passes(m, v) for m, v in flipped.items()), flipped)
        self.assertAlmostEqual(flipped["correlation of 21-day changes"], -1)
        # An extra 0.002% a day is 0.5 over 250 days.
        drift = headline.tracking({d: fed[d] * exp(0.00002 * i) for i, d in enumerate(days)}, fed)
        self.assertAlmostEqual(drift["largest 250-day difference"], 0.5)


if __name__ == "__main__":
    unittest.main()
