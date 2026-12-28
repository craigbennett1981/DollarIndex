"""The page's wording and numbers."""
import contextlib
import datetime
import io
import json
import os
import re
import shutil
import tempfile
import unittest
from html import escape as html_escape
from math import fsum
from unittest import mock
from xml.etree import ElementTree

from dollarindex import __main__ as cli
from dollarindex import NAME, VERSION, calc, ecb, moments, page


class Headline(unittest.TestCase):
    def test_12_each_case(self):
        for change, breadth, period, head, below in (
                (1.6, 88, "1M", "The dollar is up 1.6% over the past month", "The move is broad: it rose against 88% of the basket."),
                (-1.6, 12, "1Y", "The dollar is down 1.6% over the past year", "The move is broad: it fell against 88% of the basket."),
                (1.6, 58, "1M", "The dollar is up 1.6% over the past month", "The move is uneven: it rose against 58% of the basket."),
                (1.6, 41, "5Y", "The dollar is up 1.6% over the past five years, driven by a few currencies", "It rose against only 41% of the basket."),
                (-1.6, 59, "1M", "The dollar is down 1.6% over the past month, driven by a few currencies", "It fell against only 41% of the basket."),
                (0.4, 60, "1M", "The dollar is little changed over the past month", "It is up 0.4%, and rose against 60% of the basket."),
                (-0.02, 60, "1M", "The dollar is little changed over the past month", "It has moved less than 0.1%, and fell against 40% of the basket.")):
            with self.subTest(change=change, breadth=breadth):
                self.assertEqual(page.sentence(change, breadth, period), (head, below))

    def test_limits_use_the_figures_as_shown(self):
        head = lambda change, period="1M": page.sentence(change, 80, period)[0]
        self.assertIn("little", head(0.449))
        self.assertIn("up 0.5%", head(0.46))
        self.assertIn("little", head(0.24, "1W"))
        self.assertIn("up 0.3%", head(0.26, "1W"))
        self.assertIn("broad: it rose against 67%", page.sentence(2, 66.6, "1M")[1])
        self.assertIn("uneven: it rose against 66%", page.sentence(2, 66.4, "1M")[1])
        self.assertIn("since January 2011", page.sentence(2, 80, "All", "2011-01-31")[0])


class Size(unittest.TestCase):
    def test_each_case(self):
        for share, words in (
                (100, "It is the biggest monthly move since 2011."),
                (99.98, "The move is unusually large: bigger than at least 95% of monthly moves since 2011."),
                (95, "The move is unusually large: bigger than at least 95% of monthly moves since 2011."),
                (94.99, "The move is unusually large: bigger than about 9 in 10 monthly moves since 2011."),
                (72, "The move is larger than usual: bigger than about 7 in 10 monthly moves since 2011."),
                (62.9, "The move is ordinary in size: bigger than about 6 in 10 monthly moves since 2011."),
                (36, "The move is ordinary in size: bigger than about 4 in 10 monthly moves since 2011."),
                (31, "The move is smaller than usual: bigger than only about 3 in 10 monthly moves since 2011."),
                (5, "The move is smaller than usual: bigger than only about 1 in 10 monthly moves since 2011."),
                (4.99, "The move is unusually small: at least 95% of monthly moves since 2011 were bigger."),
                (None, "")):
            with self.subTest(share=share):
                self.assertEqual(page.unusual(share, "1M", "2011-01-31"), words)


class Bold(unittest.TestCase):
    def test_key_terms_in_each_wording(self):
        for text, words in (
                (page.sentence(-1.6, 33, "1W")[1], "The move is <b>broad</b>: it fell against <b>67% of the basket</b>."),
                (page.sentence(1.6, 58, "1M")[1], "The move is <b>uneven</b>: it rose against <b>58% of the basket</b>."),
                (page.sentence(1.6, 41, "5Y")[1], "It rose against only <b>41% of the basket</b>."),
                (page.sentence(0.4, 60, "1M")[1], "It is <b>up 0.4%</b>, and rose against <b>60% of the basket</b>."),
                (page.sentence(-0.02, 60, "1M")[1], "It has moved <b>less than 0.1%</b>, and fell against <b>40% of the basket</b>."),
                (page.unusual(100, "1M", "2011"), "It is the <b>biggest monthly move</b> since 2011."),
                (page.unusual(95, "1Y", "2011"), "The move is <b>unusually large</b>: bigger than at least <b>95% of yearly moves</b> since 2011."),
                (page.unusual(31, "1W", "2011"), "The move is <b>smaller than usual</b>: bigger than only about <b>3 in 10 weekly moves</b> since 2011."),
                (page.unusual(4, "1M", "2011"), "The move is <b>unusually small</b>: at least <b>95% of monthly moves</b> since 2011 were bigger."),
                ("", "")):
            with self.subTest(text=text):
                self.assertEqual(page.bold(text), words)


class Pieces(unittest.TestCase):
    def test_bars_combine_the_rest(self):
        names = ["EUR", "MXN", "CAD", "CNY", "GBP", "JPY", "TWD", "CHF", "INR", "KRW"]
        got = page.bars({c: v for c, v in zip(names, range(10, 0, -1))}, 55)
        self.assertEqual(got["rows"][0], ["Euro", 10])
        self.assertEqual(got["rows"][-1], ["2 others", 3])
        self.assertEqual(fsum(v for _, v in got["rows"]), got["total"])

    def test_the_fed_line_stops_and_the_comparison_uses_the_same_dates(self):
        dates = [f"2026-01-{d:02d}" for d in range(1, 11)]
        ours, flows = [100 + i for i in range(10)], [200 + i for i in range(10)]
        fed = {d: 50 + i for i, d in enumerate(dates[:9])}
        self.assertEqual(page.line(dates, ours, fed, 2, "1W")["fed"][-2:], [round(100 * (58 / 52 - 1), 2), None])
        got = page.comparison(dates, ours, flows, fed)["1W"]
        self.assertEqual((got["from"], got["to"]), ("2 Jan 2026", "9 Jan 2026"))
        self.assertEqual((got["ours"], got["fed"]), (round(700 / 101, 2), round(700 / 51, 2)))

    def test_the_two_parts_use_the_same_dates_as_the_feds(self):
        dates = [f"2026-01-{d:02d}" for d in range(1, 11)]
        ours, late = [100 + i for i in range(10)], [100 + 2 * i for i in range(9)] + [None]
        got = page.beside(dates, [ours, ours], [ours, late])["1W"]
        self.assertEqual((got["from"], got["to"]), ("2 Jan 2026", "9 Jan 2026"))
        self.assertEqual((got["ours"][0], got["fed"]), (round(700 / 101, 2), [round(700 / 101, 2), round(1400 / 102, 2)]))
        self.assertEqual(page.beside(dates, [ours, ours], [ours, [None] * 10]), {})

    def test_template_and_values_must_match(self):
        self.assertEqual(page.render("{{a}} {{b}} {{a}}", {"a": "{{b}}", "b": "2"}), "{{b}} 2 {{b}}")
        for fields in ({"a": "1"}, {"a": "1", "b": "2", "c": "3"}):
            with self.assertRaisesRegex(ValueError, "differ"):
                page.render("{{a}}{{b}}", fields)

    def test_turning_points_by_hand(self):
        # 100 is a low once 110 is reached. 110 is a high once 101 is reached (down 8.2%); 99 is a low once 107 is (up 8.1%); 112 has not turned yet.
        self.assertEqual(moments.turns([100, 110, 104, 101, 99, 103, 107, 112, 105]), [(0, False), (1, True), (4, False)])
        self.assertEqual(moments.turns([100, 107, 100, 107]), [])

    def test_long_lines_keep_both_ends(self):
        self.assertEqual(page.thin(3, 14), [3, 4, 9, 14])


def embedded(html):
    return json.loads(re.search(r'id="data">(.*?)</script>', html, re.S).group(1))


class Built(unittest.TestCase):
    """The page built from today's published files, and from altered copies of them."""

    @classmethod
    def setUpClass(cls):
        cls.files = {**cli.outputs(), "data/revisions.csv": cli.to_csv(cli.REVISIONS, [])}

    def altered(self, **changes):
        summary = json.loads(self.files["data/summary.json"])
        for key, value in changes.items():
            summary[key] = value
        return {**self.files, "data/summary.json": json.dumps(summary)}

    def test_every_figure_agrees_with_the_downloads(self):
        summary, content = json.loads(self.files["data/summary.json"]), page.data(self.files)
        for period, shown in content["periods"].items():
            published = summary["series"]["dollar"]["periods"][period]["change"]
            self.assertAlmostEqual(shown["line"]["ours"][-1], published, delta=0.0101)
            self.assertAlmostEqual(shown["bars"]["total"], published, delta=0.0051)
            self.assertAlmostEqual(fsum(v for _, v in shown["bars"]["rows"]), published, delta=0.06)
            self.assertAlmostEqual(fsum(g["points"] for g in shown["groups"]), published, delta=0.001)
            self.assertAlmostEqual(fsum(e["points"] for e in shown["economies"]), published, delta=0.001)
        self.assertAlmostEqual(fsum(w[1] for w in content["weights"]), 100, delta=1)
        self.assertAlmostEqual(fsum(w[2] for w in content["weights"]), 100, delta=1)

    def test_the_size_of_the_move_is_shown_only_where_the_history_is_long_enough(self):
        content, html = page.data(self.files), page.build(self.files)
        self.assertEqual([k for k, v in content["periods"].items() if v["size"]], ["1W", "1M", "1Y"])
        self.assertIn(f'<p id="size">{content["periods"]["1M"]["size"]}</p>', html)

    def test_a_little_changed_dollar_is_never_called_a_large_move(self):
        table = page.rows(self.files["data/series.csv"])
        dates, index = [r["date"] for r in table], page.column(table, "dollar")
        for period in calc.SIZED:
            sizes = list(calc.move_sizes(dates, index, period).values())
            limit = page.LITTLE_WEEK if period == "1W" else page.LITTLE
            self.assertLess(sum(s < limit for s in sizes) / len(sizes), 0.65, period)

    def test_trade_in_dollars_matches_the_weights_and_the_trade_tables(self):
        content, inputs = page.data(self.files), cli.load_inputs()
        year = content["review"] - 1
        shown = {w[0]: w for w in content["weights"]}
        self.assertAlmostEqual(fsum(w[4] for w in content["weights"]), content["trade"], delta=1.2)
        for name, weight, _, _, amount in content["weights"]:
            self.assertAlmostEqual(100 * amount / content["trade"], weight, delta=0.06, msg=name)
        goods, services = inputs["goods"][year, "mexico"], inputs["services"][year, "mexico"]
        by_hand = (goods["imports"] - goods["imports_excluded"] + goods["exports"] - goods["exports_excluded"]
                   + services["imports"] + services["exports"])
        self.assertAlmostEqual(shown["Mexican peso"][4], by_hand / 1000, delta=0.051)

    def test_every_section_with_figures_names_its_source(self):
        html = page.build(self.files)
        body = html[html.index("<header"):html.index('type="application/json"')]
        parts = re.findall(r"<(?:header|section)\b.*?</(?:header|section)>", body, re.S)
        folded = re.findall(r'<details class="fold".*?</details>', body, re.S)
        self.assertEqual((len(parts), len(folded)), (10, 6))
        for part in parts + folded:
            self.assertRegex(part, "Source")
        self.assertEqual(body.count('href="#sources"'), 13)

    def test_every_source_is_linked(self):
        summary = json.loads(self.files["data/summary.json"])
        listed = " ".join(where for _, where, _ in page.sources(summary, "18 Dec 2026"))
        for key, (_, address) in page.LINKS.items():
            if key != "files":
                self.assertIn(f'href="{address}"', listed)
        self.assertIn(f"{page.LINKS['files'][1]}\"", page.build(self.files))

    def test_a_new_imf_report_needs_a_new_link(self):
        summary = json.loads(self.files["data/summary.json"])
        summary["currency_groups"]["imf_report"] += 1
        with self.assertRaisesRegex(ValueError, "update its link"):
            page.sources(summary, None)

    def test_shown_without_javascript(self):
        html = page.build(self.files)
        still = html[:html.index("<script")]
        change = page.signed(json.loads(self.files["data/summary.json"])["series"]["dollar"]["periods"]["1M"]["change"])
        for text in (" (beta): daily", "This index is experimental", f"<dd>{change}%</dd>", "need JavaScript"):
            self.assertIn(text, still)
        self.assertLess(still.index("This index is experimental"), still.index("<h1"))
        self.assertLess(len(html.encode()), 300_000)
        self.assertEqual(re.findall(r'<(?:script|img|iframe)[^>]*src=|<link(?! rel="(?:canonical|icon|apple-touch-icon)" href="' + re.escape(page.ADDRESS) + r')[^>]*href="http|@import|url\(', html), [])  # only our own icons

    def test_local_links_are_published(self):
        html = page.build(self.files)
        self.assertEqual(re.findall(r'href="([^"#:$]+)"', html), [])  # full addresses, so a saved copy works too; a $ is filled in by the script
        self.assertEqual(set(re.findall(f'href="{page.SHOWN_AT}([^"]+)"', html)), set(self.files))

    def test_addresses_of_sections_keep_working(self):
        html = page.build(self.files)
        still = html[:html.index("<script")]
        for name in ("economies", "versus", "dxy", "sooner", "value", "tests", "sources"):  # shared before the page was tidied
            self.assertEqual(still.count(f'id="{name}"'), 1, name)
        for name in set(re.findall(r'href="#([^"]+)"', html)):
            self.assertEqual(still.count(f'id="{name}"'), 1, name)

    def test_folded_parts_give_a_short_answer(self):
        body = page.build(self.files).split("<script")[0]
        for part in re.findall(r'<details class="fold".*?</details>', body, re.S):
            self.assertRegex(part, r"<summary><span><h3>[^<]+</h3><span class=\"short\">[^<]+</span></span></summary>")
        self.assertIn("It has not been shown to be better than the Fed's.</span></span></summary>", body)

    def test_the_big_moments_follow_the_rule(self):
        content = page.data(self.files)
        fed = [(r["date"], float(r["fed_broad"])) for r in page.rows(self.files["data/series.csv"]) if r["fed_broad"]]
        early = [m for m in content["moments"] if m["date"] < "2026"]
        self.assertEqual(len(early), 8)
        theirs = [(fed[i][0], high) for i, high in moments.turns([v for _, v in fed])][:8]
        for ours, (date, high) in zip(early, theirs):  # the Fed's index turned at the same times
            self.assertEqual(ours["high"], high)
            self.assertLessEqual(abs((datetime.date.fromisoformat(ours["date"]) - datetime.date.fromisoformat(date)).days), 4)
        for period in content["periods"].values():
            for k in period["moments"]:
                self.assertIn(content["moments"][k]["date"], period["line"]["dates"])
        self.assertEqual(len(content["periods"]["All"]["moments"]), len(content["moments"]))

    def test_the_big_moments_list_starts_folded(self):
        html = page.build(self.files)
        self.assertIn('`<details${opened?" open":""}><summary>Notes on the big moments', html)  # open only if the visitor opened it

    def test_a_mark_and_the_list_give_the_same_note(self):
        html = page.build(self.files)
        self.assertEqual(html.count("${q.move} ${q.text}"), 2)  # on the chart, and in the list
        self.assertEqual((html.count("${cited(q)}"), html.count("${cited(q,1)}")), (1, 1))

    def test_every_big_moment_has_a_note_and_sources_from_the_time(self):
        for moment in page.data(self.files)["moments"]:
            self.assertIn(moment["date"], moments.NOTES)
        for date, (text, sources) in moments.NOTES.items():
            self.assertTrue(text and sources)
            self.assertNotRegex(text.lower(), r"\b(because|caused?|drove|led to|due to|thanks to|sent|pushed)\b")
            for _, on, address in sources:
                self.assertTrue(address.startswith("https://"))
                if len(on) == 7:
                    self.assertLessEqual(abs(int(on[:4]) * 12 + int(on[5:]) - int(date[:4]) * 12 - int(date[5:7])), 1)
                else:
                    self.assertLessEqual(abs((datetime.date.fromisoformat(on) - datetime.date.fromisoformat(date)).days), moments.NEAR)

    def test_a_big_moment_without_a_note_is_still_marked(self):
        with mock.patch.dict(moments.NOTES, clear=True):
            shown = page.data(self.files)["moments"]
        self.assertGreaterEqual(len(shown), 8)
        self.assertTrue(all(m["move"] and m["text"] == "" and m["sources"] == [] for m in shown))

    def test_no_link_starts_a_download(self):
        for address in re.findall(r'href="(http[^"]+)"', page.build(self.files)):
            if not address.startswith("https://github.com/"):
                self.assertNotRegex(address, r"\.(csv|json|xlsx?|zip|txt)$")

    def test_an_empty_revisions_file_is_labelled(self):
        self.assertIn(">Revisions (none so far)<", page.build(self.files))
        log = cli.to_csv(cli.REVISIONS, [["2020-01-02", "dollar", "2015-01-02", "2015-01-05", 2, "2015-01-02", 1, 2, "x"]])
        self.assertIn(">Revisions<", page.build({**self.files, "data/revisions.csv": log}))

    def test_normal_day_has_no_notices(self):
        self.assertEqual(page.build(self.files).count('<p class="warn"'), 2)  # beta, and the hidden late one

    def test_dismissing_the_beta_notice_leaves_a_way_back(self):
        html = page.build(self.files)
        self.assertIn("Dismiss this notice", html)
        self.assertNotIn("Dismiss this notice", html[:html.index("<script")])  # no button that needs a script to work
        self.assertIn('class="beta" href="#beta"', html)

    def test_weights_overdue(self):
        self.assertIn("trade weights are not ready yet", page.build(self.altered(weights_overdue=True)))

    def test_a_revision_brings_up_no_notice(self):
        found = json.loads(self.files["data/summary.json"])["data_date"]
        log = cli.to_csv(cli.REVISIONS, [[found, "dollar", "2015-01-02", "2015-01-05", 2, "2015-01-02", 1, 2, "x"]])
        html = page.build({**self.files, "data/revisions.csv": log})
        self.assertEqual(html.count('<p class="warn"'), 2)
        self.assertIn('data/revisions.csv">Revisions</a>', html)  # still linked under "Data and method"

    def test_without_the_fed(self):
        table = page.rows(self.files["data/series.csv"])
        columns = [c for c in table[0] if c != "fed_broad"]
        files = {**self.files, "data/series.csv": cli.to_csv(columns, [[r[c] for c in columns] for r in table])}
        html, content = page.build(files), page.data(files)
        self.assertIn("Fed&#x27;s index is not available today", html)
        self.assertIsNone(content["fed_to"])
        self.assertTrue(all(p["beside"] for p in content["periods"].values()))  # the Fed's two parts are separate files
        self.assertTrue(all(p["compare"] is None and not any(p["line"]["fed"]) for p in content["periods"].values()))

    def test_the_claim_follows_the_results(self):
        self.assertIn("passed all five", page.tested(self.files["data/tracking.csv"])[1])
        failed = self.files["data/tracking.csv"].replace("True", "False", 1)
        head, below = page.tested(failed)
        self.assertIn("does not track", head)
        self.assertIn("missed 1 of the five tests set in advance: correlation of 5-day changes.", below)

    def test_the_split_is_shown_only_if_it_passed(self):
        text = self.files["data/tracking.csv"]
        self.assertIn("passed all 11 tests", page.build(self.files))
        with self.assertRaisesRegex(ValueError, "take it off the page"):
            page.split_tested(text.replace(",2.5,True", ",2.5,False"))
        with self.assertRaisesRegex(ValueError, "take it off the page"):
            page.split_tested("\n".join(line for line in text.splitlines() if line.startswith(("index", "dollar"))))

    def test_without_the_feds_two_parts(self):
        table = page.rows(self.files["data/series.csv"])
        columns = [c for c in table[0] if c not in ("fed_advanced", "fed_emerging")]
        files = {**self.files, "data/series.csv": cli.to_csv(columns, [[r[c] for c in columns] for r in table])}
        self.assertTrue(all(p["beside"] is None and p["compare"] for p in page.data(files)["periods"].values()))
        page.build(files)

    def test_the_sooner_section_follows_its_results(self):
        text = self.files["data/sooner.csv"]
        found = {r["measure"]: float(r["result"]) for r in page.rows(text) if r["fed_values"] == "today"}
        first, misses, drawn = page.sooner(text)
        self.assertIn(f"{100 - 100 * found['rmse, ours'] / found['rmse, none']:.0f}% smaller than assuming", first)
        self.assertIn(f"missed by {found['largest error']:.2f}, in November 2022", misses)
        self.assertIn(f"<output>{found['rmse, ours']:.2f}</output>", drawn)
        html = page.build(self.files)
        self.assertIn("The real check is still running", html[:html.index("<script")])
        with self.assertRaisesRegex(ValueError, "sooner test failed"):
            page.sooner(text.replace("True", "False", 1))

    def test_the_dxy_section_uses_only_our_own_changes(self):
        summary = json.loads(self.files["data/summary.json"])
        self.assertAlmostEqual(fsum(page.DXY.values()), 100)
        weights = {"EUR": 21.84, "CNY": 7.8, "MXN": 14.72}
        for part, change in (("advanced", 7.52), ("emerging", -0.31)):
            summary["economies"][part]["periods"]["1Y"]["change"] = change
        summary["series"]["dollar"]["periods"]["1Y"]["change"] = 0.04
        summary["data_date"] = "2026-12-24"
        example, table = page.beside_dxy(summary, weights, 2025)
        self.assertEqual(example, "Over the year to 24 Dec 2026, the dollar rose 7.5% against advanced economies and fell 0.3% "
                                  "against emerging ones. Our index covers both, and hardly moved.")
        for row in ("<td>Euro&#x27;s weight</td><td>21.8%</td><td>57.6%</td>", "<td>22.5%</td><td>Left out</td>", "<td>US trade in 2025</td>"):
            self.assertIn(row, table)
        still = page.build(self.files).split("<script type=")[0]
        self.assertIn("Why doesn't this match the DXY?", still)  # shown without JavaScript
        self.assertIn(f'href="{page.DXY_CHART}"', still)

    def test_the_version_is_the_spec_s(self):
        self.assertIn(f"Status: draft v{VERSION},", cli.read(os.path.join(cli.ROOT, "docs", "index-spec.md")))

    def test_the_name_is_the_same_everywhere(self):
        html = page.build(self.files)
        for text in (f"<title>{NAME} (beta): ", f'og:title" content="{NAME} (beta): ', f'<p class="name">{NAME}</p>'):
            self.assertIn(text, html)
        self.assertNotIn("Dollar index", html)  # the name used before
        self.assertEqual(json.loads(self.files["data/summary.json"])["name"], NAME)
        for name, title in (("README.md", f"# {NAME} (beta)"), ("docs/index-spec.md", f"# {NAME} specification")):
            self.assertEqual(cli.read(os.path.join(cli.ROOT, *name.split("/"))).splitlines()[0], title)

    def test_what_search_engines_read(self):
        html, summary = page.build(self.files), json.loads(self.files["data/summary.json"])
        title, about = (re.search(p, html)[1] for p in ("<title>(.*?)</title>", 'name="description" content="(.*?)"'))
        self.assertLessEqual(len(title), 65)
        self.assertLessEqual(len(about), 160)
        self.assertEqual(html.count(f'<link rel="canonical" href="{page.ADDRESS}">'), 1)
        site, dataset = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html)[1])["@graph"]
        self.assertEqual((site["name"], dataset["dateModified"]), (NAME, summary["data_date"]))
        self.assertIn("beta", dataset["name"])
        self.assertIn("not official", dataset["description"])
        self.assertIn(f"against {len(page.data(self.files)['weights'])} currencies, weighted by trade</p>", html)

    def test_the_picture_for_shared_links(self):
        self.assertIn(f'og:image" content="{page.ADDRESS}{page.PICTURE}"', page.build(self.files))
        with open(os.path.join(cli.ROOT, "site", page.PICTURE), "rb") as file:
            head = file.read(24)
            size = file.seek(0, os.SEEK_END)
        self.assertEqual(head[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual((int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")), (1200, 630))
        self.assertLess(size, 300_000)

    def test_the_icon_in_the_browser_tab(self):
        starts = {"favicon.ico": b"\0\0\1\0\3\0", "favicon.svg": b"<svg ", "apple-touch-icon.png": b"\x89PNG"}
        for html in (page.build(self.files), page.terms()):
            self.assertEqual(re.findall(r'<link rel="(?:icon|apple-touch-icon)" href="([^"]+)"', html), [page.ADDRESS + name for name in starts])
        for name, start in starts.items():
            with open(os.path.join(cli.ROOT, "site", name), "rb") as file:
                found = file.read()
            self.assertTrue(found.startswith(start), name)
            self.assertLess(len(found), 10_000)

    def test_the_small_chart_agrees_with_the_page(self):
        content, summary = page.data(self.files), json.loads(self.files["data/summary.json"])
        html = page.embed(self.files)
        shown = embedded(html)
        self.assertEqual(list(shown["periods"]), list(page.PERIODS))
        for period, small in shown["periods"].items():
            main = content["periods"][period]
            self.assertEqual((small["head"], small["span"], small["dates"], small["ours"]),
                             (main["head"], "since " + main["from"], main["line"]["dates"], main["line"]["ours"]))
            self.assertEqual(page.bold(small["below"]), main["below"])
            self.assertAlmostEqual(small["ours"][-1], summary["series"]["dollar"]["periods"][period]["change"], delta=0.0051)
        self.assertEqual(shown["date"], summary["data_date"])
        self.assertLess(len(html.encode()), 60_000)

    def test_the_small_chart_says_what_it_is_without_a_script(self):
        still = page.embed(self.files).split("<script")[0]
        month = page.data(self.files)["periods"]["1M"]
        for text in (NAME, ">Beta</a>", month["head"], "Data to " + page.day(page.data(self.files)["date"]), "not for decisions",
                     "Source: our calculation", f'href="{page.ADDRESS}"', "data-guide.md#reusing-the-data"):
            self.assertIn(text, still)
        for link in re.findall("<a [^>]*>", still):
            self.assertIn('target="_blank" rel="nofollow noopener"', link)
        self.assertEqual(re.findall(r'<(?:script|img|iframe)[^>]*src=|<link[^>]*href="http|@import|url\(|localStorage|cookie', page.embed(self.files)), [])
        self.assertEqual(re.findall(r"fetch\([^)]*\)", page.embed(self.files)), ["fetch(`embed/${n}?v=${X.files}`)"])  # its own files only, for a site's own dates

    def test_the_code_for_other_websites(self):
        html = page.build(self.files)
        code = page.embed_code()
        self.assertIn(html_escape(code) + "</textarea>", html)
        self.assertIn(f'src="{page.ADDRESS}embed.html#period={page.DEFAULT}&theme=light"', code)
        self.assertIn(f"{NAME} (beta)", code)
        self.assertIn(code + "\n", cli.read(os.path.join(cli.ROOT, "README.md")))
        chooser = re.search(r'<select id="ep">(.*?)</select>', html)[1]
        self.assertEqual(re.findall('value="([^"]+)"', chooser), [*page.PERIODS, "own"])
        self.assertIn(f'value="{page.DEFAULT}" selected', chooser)

    def test_the_sitemap_follows_the_data(self):
        found = page.for_crawlers(self.altered(data_date="2026-01-02"))
        entry = ElementTree.fromstring(found["sitemap.xml"].encode())[0]
        self.assertEqual([part.text for part in entry], [page.ADDRESS, "2026-01-02"])
        self.assertIn(f"Sitemap: {page.ADDRESS}sitemap.xml", found["robots.txt"])

    def test_the_terms_are_linked_and_agree_with_the_licences(self):
        html, small = page.terms(), page.embed(self.files).split("<script")[0]
        address = page.ADDRESS + page.TERMS
        self.assertEqual(address, "https://opendollarindex.com/terms.html")  # others link to it, so it must not change
        still = page.build(self.files).split("<script")[0]
        self.assertIn(f'href="{address}"', still[still.index("<footer"):])
        self.assertIn(f'href="{address}"', small)
        self.assertIn(address, page.for_crawlers(self.files)["sitemap.xml"])
        for name in ("README.md", "docs/data-guide.md"):
            self.assertIn(f"]({address})", cli.read(os.path.join(cli.ROOT, *name.split("/"))))
        guide = cli.read(os.path.join(cli.ROOT, "docs", "data-guide.md"))
        for text in ("https://creativecommons.org/licenses/by/4.0/", *(page.LINKS[k][1] for k in ("taiwan_licence", "norway_licence"))):
            self.assertIn(text, html)
            self.assertIn(text, guide)
        for text in ("not financial advice", "late, incomplete or wrong", "past values can change", "MIT licence", "as far as the law allows"):
            self.assertIn(text, html)
        self.assertEqual(re.findall(r"<script|<img|<iframe|<link(?! rel=\"(?:canonical|icon|apple-touch-icon)\")|@import|url\(", html), [])

    def test_what_the_terms_say_about_privacy_is_true(self):
        self.assertIn("no accounts, cookies, advertising or visitor tracking", page.terms())
        for html in (page.build(self.files), page.embed(self.files)):
            self.assertEqual(re.findall(r"document\.cookie|sendBeacon|XMLHttpRequest|WebSocket", html), [])
            for asked in re.findall(r"fetch\(([^)]*)\)", html):
                self.assertRegex(asked, "^`(data|embed)/")  # our own files only

    def test_links_within_the_terms_work(self):
        still = page.build(self.files).split("<script")[0]
        for name in re.findall(f'href="{page.ADDRESS}#([^"]+)"', page.terms()):
            self.assertEqual(still.count(f'id="{name}"'), 1, name)

    def test_mismatched_files_are_refused(self):
        with self.assertRaisesRegex(ValueError, "different dates"):
            page.data(self.altered(data_date="2026-01-01"))


class Revisions(unittest.TestCase):
    HEAD = "date,dollar,dollar_managed,fed_broad\n"

    def test_what_counts(self):
        old = self.HEAD + "2026-01-01,100,100,100\n2026-01-02,101,,99\n2026-01-05,102,100,98\n"
        new = self.HEAD + "2026-01-01,100.0001,100,90\n2026-01-02,101.5,,91\n2026-01-05,103,100,92\n2026-01-06,9,9,9\n"
        # Rounding, new days and the Fed's own revisions do not count.
        self.assertEqual(cli.find_revisions(old, new), [["dollar", "2026-01-02", "2026-01-05", 2, "2026-01-05", "102", "103"]])
        self.assertEqual(cli.find_revisions(new, old)[0][:4], ["dollar", "2026-01-02", "2026-01-06", 3])

    def test_a_change_needs_a_reason_and_is_logged_once(self):
        old, today = cli.ROOT, "2026-12-28"
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stderr(io.StringIO()):
            shutil.copytree(cli.path(), os.path.join(folder, "data"), ignore=shutil.ignore_patterns("raw"))
            try:
                cli.ROOT = folder
                cli.build(today=today)
                rates = cli.path("ecb", "eurofxref-hist.csv")
                text = cli.read(rates)
                line = next(x for x in text.splitlines() if x.startswith("2020-06-01,"))
                usd = line.split(",")[1]
                ecb.write_atomic(rates, text.replace(line, line.replace(usd, str(float(usd) * 1.01), 1)))
                with self.assertRaisesRegex(ValueError, "no source was revised"):
                    cli.build(today=today)
                self.assertEqual(cli.table(cli.published("data/revisions.csv")), [])
                cli.save_revisions(cli.path("ecb", "revisions.csv"), today, [["2020-06-01", "USD", usd, "x"]])
                cli.build(today=today)
                cli.build(today=today)
                log = cli.table(cli.published("data/revisions.csv"))
                self.assertEqual({(r["first_date"], r["last_date"], r["reason"]) for r in log},
                                 {("2020-06-01", "2020-06-01", "The ECB revised a past rate")})
                cli.check()
            finally:
                cli.ROOT = old


if __name__ == "__main__":
    unittest.main()
