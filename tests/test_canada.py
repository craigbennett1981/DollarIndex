"""Bank of Canada rates: reading them, and joining them to the others."""
import contextlib
import io
import unittest
from unittest import mock

from dollarindex import __main__ as cli
from dollarindex import calc, canada


def file(*rows):
    return ('"TERMS"\n\n"OBSERVATIONS"\n' + ",".join(f'"{c}"' for c in ("date", *canada.COLUMNS)) + "\n"
            + "".join(",".join(f'"{v}"' for v in (date, *(quotes.get(c, "") for c in canada.COLUMNS))) + "\n" for date, quotes in rows))


class Canada(unittest.TestCase):
    def test_reads_and_crosses_through_the_us_dollar(self):
        rows = canada.parse(file(("2026-01-05", {"FXUSDCAD": "1.25", "FXEURCAD": "1.5"}), ("2026-01-06", {"FXEURCAD": "1.5"})))
        self.assertEqual(list(rows), ["2026-01-05"])  # no US dollar rate, no day
        self.assertEqual(canada.per_dollar(rows["2026-01-05"], "EUR"), 1.25 / 1.5)
        self.assertEqual(canada.per_dollar(rows["2026-01-05"], "CAD"), 1.25)
        self.assertIsNone(canada.per_dollar(rows["2026-01-05"], "THB"))
        self.assertIsNone(canada.per_dollar(rows["2026-01-05"], "IDR"))

    def test_rejects_bad_files(self):
        good = ("2026-01-05", {"FXUSDCAD": "1.25"})
        for text in ("<html>busy</html>", file(), file(good, good), file(("2026-01-05", {"FXUSDCAD": "0"})),
                     file(good).replace("FXEURCAD", "FXEUR")):
            with self.subTest(text[:40]), self.assertRaises(ValueError):
                canada.parse(text)

    def test_a_missing_day_is_estimated_and_then_replaced(self):
        rows = {d: {"FXUSDCAD": "1.0", "FXEURCAD": q} for d, q in (("b", "0.5"), ("d", "0.4"))}
        self.assertEqual(canada.splice("abcd", [1.0, 1.6, 1.76, 9.0], rows, "EUR"), [1.0, 2.0, 2.0 * 1.76 / 1.6, 2.5])

    def test_a_day_waits_for_the_bank(self):
        rows = {"2026-01-02": {"USD": "1.25"}, "2026-01-05": {"USD": "1.2"}, "2026-01-06": {"USD": "1.1"}}
        held = {"dollar": calc.Schedule([("2026-01-01", {"EUR": 1.0})])}
        for bank, last in ((["2026-01-02"], "2026-01-02"), (["2026-01-02", "2026-01-06"], "2026-01-06")):
            stored = {d: {"FXUSDCAD": "1.4", "FXEURCAD": "1.6"} for d in bank}
            with mock.patch.object(cli.ecb, "parse", return_value=rows), mock.patch.object(cli, "load_other", return_value=stored):
                self.assertEqual(cli.load_rates(held).dates[-1], last)
        with mock.patch.object(cli.ecb, "parse", return_value=rows), mock.patch.object(cli, "load_other", return_value={}):
            with self.assertRaisesRegex(ValueError, "no stored rates"):
                cli.load_rates(held)

    def test_published_data_cannot_go_back(self):
        with mock.patch.object(cli, "last_published", return_value="2999-01-01"), contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaisesRegex(ValueError, "go back"):
                cli.build("x")


if __name__ == "__main__":
    unittest.main()
