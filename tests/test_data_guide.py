"""The guide to the data files describes what is really published."""
import csv
import json
import os
import re
import unittest

from dollarindex import __main__ as cli


class Guide(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {k[5:]: v for k, v in cli.outputs().items() if k.startswith("data/")}
        cls.files["revisions.csv"] = ",".join(cli.REVISIONS) + "\n"
        cls.text = cli.read(os.path.join(cli.ROOT, "docs", "data-guide.md"))
        cls.parts = {m[0].strip(): m[1] for m in re.findall(r"^### ([^\n]*)\n(.*?)(?=^##)", cls.text, re.M | re.S)}

    def part(self, name):
        return next(body for title, body in self.parts.items() if name in title.split())

    def test_every_file_is_linked(self):
        for name in self.files:
            self.assertIn(f"](../site/data/{name})", self.text)
        for name in re.findall(r"\]\(\.\./site/data/([^)]*)\)", self.text):
            self.assertIn(name, self.files)

    def test_every_column_is_explained(self):
        for name, text in self.files.items():
            if name.endswith(".csv") and name != "currencies.csv":
                header, body = next(csv.reader(text.splitlines())), self.part(name)
                for column in header:
                    self.assertRegex(body, rf"(?m)^\|[^|]*`{column}`", f"{name}: {column}")
        self.assertRegex(self.part("weights.csv"), "`" + "` or `".join(["managed or unclassified", "neither"]) + "`")

    def test_every_summary_field_is_explained(self):
        summary, body = json.loads(self.files["summary.json"]), self.part("summary.json")
        fields = {*summary, *(k for p in summary["series"]["dollar"]["periods"].values() for k in p)}
        for field in fields:
            self.assertIn(f"`{field}`", body)
        for period in summary["series"]["dollar"]["periods"]:
            self.assertIn(f"`{period}`", self.part("contributions.json"))

    def test_links_inside_the_repository_work(self):
        for target in re.findall(r"\]\(((?!https?:)[^)]+)\)", self.text):
            name, _, anchor = target.partition("#")
            path = os.path.normpath(os.path.join(cli.ROOT, "docs", name or "data-guide.md"))
            if name.startswith("../site/data/"):
                continue  # checked above; the file may not be built yet
            page = cli.read(path)
            if anchor:
                titles = re.findall(r"^#+ (.*)", page, re.M)
                self.assertIn(anchor, {re.sub(r"[^\w\- ]", "", t.lower()).replace(" ", "-") for t in titles}, target)
