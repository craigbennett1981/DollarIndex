"""The fetcher, without the network."""
import contextlib
import io
import os
import shutil
import tempfile
import unittest
import unittest.mock

from dollarindex import __main__ as cli
from dollarindex import calc, canada, ecb

HEAD = "Date,USD,GBP,XXX,\n"
ONE = HEAD + "2026-01-02,1.25,0.8,N/A,\n2026-01-01,1.2,0.81,N/A,\n"
TWO = HEAD + "2026-01-05,1.3,0.79,N/A,\n" + ONE[len(HEAD):]
TAIWAN = '[{"日期":"20260102","NTD_USD":"31.5"},{"日期":"20251231","NTD_USD":"31.4"}]'

NORWAY = """BASE_CUR;QUOTE_CUR;UNIT_MULT;TIME_PERIOD;OBS_VALUE
USD;NOK;0;2026-01-01;10.0
USD;NOK;0;2026-01-02;10.1
VND;NOK;2;2026-01-02;0.0385
"""

CANADA = '"OBSERVATIONS"\n' + ",".join(["date", *canada.COLUMNS]) + "\n2026-01-02," + ",".join(["1.5"] * len(canada.COLUMNS)) + "\n"

FED = "observation_date,DTWEXBGS\n2025-12-31,120\n2026-01-01,.\n2026-01-02,121\n"


class Fetch(unittest.TestCase):
    def setUp(self):
        self.root, self.old_root = tempfile.mkdtemp(), cli.ROOT
        cli.ROOT, self.fed = self.root, FED
        held = {"dollar": calc.Schedule([("2026-01-01", {"EUR": 0.6, "GBP": 0.4})])}
        patch = unittest.mock.patch.object(cli, "load_schedules", return_value=held)
        patch.start()
        self.addCleanup(patch.stop)

    def tearDown(self):
        cli.ROOT = self.old_root
        shutil.rmtree(self.root)

    def fetch(self, text, today="2026-01-06"):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            cli.fetch(lambda: text, today, lambda: TAIWAN, lambda series: self.fed, lambda: NORWAY, lambda: CANADA)
        return out.getvalue()

    def stored(self):
        return cli.read(cli.path("ecb", "eurofxref-hist.csv"))

    def test_only_new_data_counts_as_a_change(self):
        self.assertEqual(self.fetch(ONE), "changed=true\n")
        self.assertEqual(self.fetch(ONE), "changed=false\n")
        self.assertEqual(self.fetch(TWO), "changed=true\n")
        self.assertEqual(self.stored(), TWO)

    def test_revisions_are_logged_and_kept(self):
        self.fetch(ONE)
        self.assertEqual(self.fetch(ONE.replace("0.81", "0.82")), "changed=true\n")
        self.fetch(ONE.replace("0.81", "0.83"))
        log = cli.table(cli.path("ecb", "revisions.csv"))
        self.assertEqual([(r["old"], r["new"]) for r in log], [("0.81", "0.82"), ("0.82", "0.83")])

    def test_the_fed_index_is_optional(self):
        self.fetch(ONE)
        self.assertEqual(cli.load_fed(), {"2025-12-31": 120, "2026-01-02": 121})
        for self.fed in ("<html>busy</html>", "", FED.replace("2026-01-02,121\n", ""), FED.replace("121", "-1")):
            with self.subTest(self.fed):
                self.assertEqual(self.fetch(ONE), "changed=false\n")
                self.assertEqual(len(cli.load_fed()), 2)
        self.fed = FED + "2026-01-05,122\n"
        self.assertEqual(self.fetch(ONE), "changed=true\n")

    def test_bad_files_leave_the_store_alone(self):
        self.fetch(TWO)
        bad = {
            "goes back": ONE,
            "missing 1 dates": TWO.replace("2026-01-01,1.2,0.81,N/A,\n", ""),
            "no 2026-01-06 rate for GBP": HEAD + "2026-01-06,1.3,N/A,N/A,\n" + TWO[len(HEAD):],
            "future": HEAD + "2027-01-06,1.3,0.8,N/A,\n" + TWO[len(HEAD):],
            "no rates": HEAD,
        }
        for message, text in bad.items():
            with self.subTest(message), self.assertRaisesRegex(ValueError, message):
                self.fetch(text)
            self.assertEqual(self.stored(), TWO)


class Periods(unittest.TestCase):
    def test_periods_follow_the_calendar(self):
        self.assertEqual(calc.months_before("2026-03-31", 1), "2026-02-28")
        self.assertEqual(calc.months_before("2026-01-15", 1), "2025-12-15")
        self.assertEqual(calc.months_before("2028-02-29", 12), "2027-02-28")
        dates = ["2025-12-23", "2025-12-29", "2026-11-23", "2026-11-25", "2026-12-23", "2026-12-24"]
        self.assertEqual(calc.period_starts(dates), {"1D": 4, "1W": 3, "1M": 2, "1Y": 0, "5Y": 0, "All": 0})


if __name__ == "__main__":
    unittest.main()
