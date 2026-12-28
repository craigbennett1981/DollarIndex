"""The chart for other websites, for a site's own dates. Rules: "With a site owner's own dates" in the spec.

It must say exactly what the main page says for the same dates, though it reads much smaller files.
"""
import gzip
import json
import os
import random
import re
import shutil
import subprocess
import tempfile
import unittest

from dollarindex import __main__ as cli
from dollarindex import page

NODE = shutil.which("node")
SEED = 20261228
RUN = """
const fs=require("fs"),[,,code,given]=process.argv,{X,files,small,pairs,finds}=JSON.parse(fs.readFileSync(given));
const [ownDates,smallDates,dayRow]=new Function(["date-rules","dates","embed-dates"].map(n=>fs.readFileSync(code+"/"+n+".js","utf8")).join("")+"\\nreturn[ownDates,smallDates,dayRow]")();
const own=ownDates(X,files),mini=smallDates(JSON.parse(small["embed/days.json"])),row=d=>dayRow(small["embed/"+d.slice(0,4)+".csv"],d);
fs.writeFileSync(given,JSON.stringify({latest:mini.latest,
pairs:pairs.map(([a,b])=>{const P=own.period(a,b);return[{head:P.head,below:P.below.replace(/<.?b>/g,""),span:P.span,weekly:P.weekly,dates:P.line.dates,ours:P.line.ours},mini.period(a,b,row(own.dates[a]),row(own.dates[b]))]}),
finds:finds.map(f=>[own.find(...f),mini.find(...f)])}));
"""


def ask(files, content, pairs=(), finds=(), small=None):
    with tempfile.TemporaryDirectory() as folder:
        given, run = os.path.join(folder, "given.json"), os.path.join(folder, "run.cjs")
        with open(given, "w", encoding="utf-8") as file:
            json.dump({"X": content, "files": {n: files[f"data/{n}.csv"] for n in page.OWN_DATES}, "pairs": pairs, "finds": finds,
                       "small": small or page.embed_dates(files)}, file)
        with open(run, "w", encoding="utf-8") as file:
            file.write(RUN)
        done = subprocess.run([NODE, run, os.path.join(cli.ROOT, "dollarindex"), given], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr)
        with open(given, encoding="utf-8") as file:
            return json.load(file)


@unittest.skipUnless(NODE or os.environ.get("CI"), "needs Node")
class SmallChart(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {**cli.outputs(), "data/revisions.csv": cli.to_csv(cli.REVISIONS, [])}
        cls.content, cls.small = page.data(cls.files), page.embed_dates(cls.files)
        cls.dates = [r["date"] for r in page.rows(cls.files["data/series.csv"])]

    def test_it_says_what_the_page_says(self):
        draw, last = random.Random(SEED), len(self.dates) - 1
        pairs = [sorted(draw.sample(range(last + 1), 2)) for _ in range(300)] + [[draw.randrange(last), last] for _ in range(50)]
        found = ask(self.files, self.content, pairs)["pairs"]
        self.assertEqual(len(found), 350)
        for pair, (theirs, ours) in zip(pairs, found):
            self.assertTrue(ours.pop("own"))
            self.assertEqual(ours, theirs, pair)

    def test_it_uses_the_same_days_and_refuses_the_same_ones(self):
        last = self.dates[-1]
        finds = [("2024-11-05", "2025-01-20"), ("2024-11-09", "2025-01-19"), ("2025-01-20", "2024-11-05"), ("2024-11-09", "2024-11-10"),
                 ("2011-01-30", last), ("2024-11-05", "2099-01-01"), ("", last), ("2024-13-45", last), ("<b>", "x")]
        found = ask(self.files, self.content, finds=finds)
        self.assertEqual(found["latest"], last)
        for theirs, ours in found["finds"]:
            self.assertEqual(ours, theirs)
        self.assertEqual(["wrong" in ours for _, ours in found["finds"]], [False] * 2 + [True] * 7)

    def test_without_an_end_it_moves_on_when_a_day_is_added(self):
        cut = {**self.files}
        for name in ("series", "currencies"):
            cut[f"data/{name}.csv"] = "\n".join(self.files[f"data/{name}.csv"].splitlines()[:-1]) + "\n"
        self.assertEqual(json.loads(page.embed_dates(cut)["embed/days.json"])["dates"][-1], self.dates[-2])
        self.assertEqual(json.loads(self.small["embed/days.json"])["dates"][-1], self.dates[-1])
        version = lambda files: json.loads(re.search(r'id="data">(.*?)</script>', page.embed(files), re.S)[1])["files"]
        self.assertNotEqual(version(self.files), version({**self.files, "data/weights.csv": self.files["data/weights.csv"].replace("21.", "22.")}))

    def test_it_stays_light(self):
        size = {name: len(gzip.compress(text.encode(), 6)) for name, text in self.small.items()}
        base = size.pop("embed/days.json")
        self.assertLess(base + sum(sorted(size.values())[-2:]), 80_000)

    def test_every_day_is_in_its_year_s_file(self):
        held = [line[:10] for name, text in sorted(self.small.items()) if name.endswith(".csv") for line in text.splitlines()[1:]]
        self.assertEqual(held, self.dates)
        self.assertEqual(set(self.small), {"embed/days.json", *(f"embed/{y}.csv" for y in {d[:4] for d in self.dates})})


if __name__ == "__main__":
    unittest.main()
