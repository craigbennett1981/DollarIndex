"""Turn the statistical agencies' files into small tables in data/inputs/.

Run once a year with `python3 -m dollarindex inputs`. Amounts are millions of US dollars.
Raw downloads are kept in data/raw/, which is not committed; data/inputs/files.csv records
where each came from and its checksum.
"""
import csv
import email
import hashlib
import html
import io
import re
import urllib.request
import xml.etree.ElementTree as ElementTree
import zipfile

from .countries import EURO, SCOPE, canonical

TIC = "https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/"
CENSUS = "https://www.census.gov/foreign-trade/statistics/product/enduse/"
ARCHIVE = "https://web.archive.org/web/{}id_/http://www.census.gov/foreign-trade/statistics/product/enduse/"
SURVEYS = {
    **{y: f"shc{y}r-appx.mht" for y in range(2007, 2013)},
    2013: "shc2013_appendix.zip", 2014: "shc2014_appendix.zip",
    2015: "shca2015_appendix_and_exhibits.zip", 2016: "shc2016_appendix.zip",
    **{y: f"shca{y}_appendix.zip" for y in (2017, 2018, 2019, 2020)},
    2021: "shc2021_appendix.zip",
    **{y: f"shca{y}_appendix.zip" for y in (2022, 2023, 2024)},
}
FILES = {
    # Each Census workbook holds ten years, so earlier ones come from archived copies.
    "enduse_imports_2017.xlsx": ARCHIVE.format("20170206201033") + "imports/enduse_imports.xlsx",
    "enduse_exports_2017.xlsx": ARCHIVE.format("20170203142834") + "exports/enduse_exports.xlsx",
    "enduse_imports_2025.xlsx": ARCHIVE.format("20250204070137") + "imports/enduse_imports.xlsx",
    "enduse_exports_2025.xlsx": ARCHIVE.format("20250428015205") + "exports/enduse_exports.xlsx",
    "enduse_imports.xlsx": CENSUS + "imports/enduse_imports.xlsx",
    "enduse_exports.xlsx": CENSUS + "exports/enduse_exports.xlsx",
    "IntlServ_T2.2_TotalServ.csv":
        "https://apps.bea.gov/international/bp_web/tables/CSVNEW/IntlServ_T2.2_TotalServ.csv",
    "portfolio_holdings.zip": "https://www.federalreserve.gov/econres/notes/feds-notes/portfolio_holdings.zip",
    "shlhistdat.txt": TIC + "shlhistdat.txt",
    "lb_globl.txt": TIC + "lb_globl.txt",
    "cb_globl.txt": TIC + "cb_globl.txt",
    **{name: TIC + name for name in SURVEYS.values()},
}
FIRST = 2007
MAX_BYTES = 50_000_000


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "dollarindex"})
    with urllib.request.urlopen(request, timeout=90) as response:
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError(f"{url} is unexpectedly large")
    return data


def number(text):
    """An amount, 0 for '*' (under half a million), or None if not available."""
    text = text.replace(",", "").strip()
    if text == "*":
        return 0.0
    try:
        return float(text)
    except ValueError:
        return None


def need(value, what):
    if value is None:
        raise ValueError(f"no figure for {what}")
    return value


# --- Trade -----------------------------------------------------------------

def sheet_rows(data):
    """Rows of a workbook's first sheet as lists of text."""
    ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    with zipfile.ZipFile(io.BytesIO(data)) as book:
        shared = ["".join(t.text or "" for t in item.iter(ns + "t"))
                  for item in ElementTree.fromstring(book.read("xl/sharedStrings.xml")).iter(ns + "si")]
        sheet = ElementTree.fromstring(book.read("xl/worksheets/sheet1.xml"))
    for row in sheet.iter(ns + "row"):
        out = {}
        for cell in row.iter(ns + "c"):
            value = cell.find(ns + "v")
            if value is not None:
                column = re.match("[A-Z]+", cell.get("r"))[0]
                out[column] = shared[int(value.text)] if cell.get("t") == "s" else value.text
        yield out


def excluded(code, flow):
    """The Fed's exclusions, by end-use code: gold, military goods and oil."""
    if flow == "imports":
        return code in ("14270", "50000", "50010") or code.startswith("100")
    return code == "12260" or code.startswith("5") or code.startswith("111")


def goods(raw):
    """{(year, country): {imports, exports, imports_excluded, exports_excluded}}"""
    out = {}
    for flow in ("imports", "exports"):
        # The current workbook comes last, so its figures replace archived ones.
        for name in (f"enduse_{flow}_2017.xlsx", f"enduse_{flow}_2025.xlsx", f"enduse_{flow}.xlsx"):
            rows = sheet_rows(raw[name])
            header = next(rows)
            years = {c: 2000 + int(t[6:]) for c, t in header.items() if t.startswith("value_")}
            columns = {t: c for c, t in header.items()}
            total = {}
            for row in rows:
                country = canonical(row[columns["CTY_DESC"]])
                if country not in SCOPE and country != "world total":
                    continue
                code = row[columns["END_USE"]]
                for column, year in years.items():
                    amount = float(row.get(column) or 0) / 1e6
                    entry = total.setdefault((year, country), [0.0, 0.0])
                    entry[0] += amount
                    entry[1] += amount if excluded(code, flow) else 0
            for (year, country), (amount, left_out) in total.items():
                if year >= FIRST:
                    out.setdefault((year, country), {}).update(
                        {flow: amount, flow + "_excluded": left_out})
    years = {year for year, _ in out}
    if years != set(range(FIRST, max(years) + 1)):
        raise ValueError(f"goods trade has gaps; it covers {sorted(years)}")
    return out


def services(raw):
    """{(year, country): {imports, exports}}"""
    rows = list(csv.reader(io.StringIO(raw["IntlServ_T2.2_TotalServ.csv"].decode("cp1252"))))
    flows, years = rows[4], rows[6]
    out = {}
    for row in rows[7:]:
        country = canonical(row[1]) if len(row) == len(years) else ""
        country = {"all countries": "world total"}.get(country, country)
        if country not in SCOPE and country != "world total":
            continue
        for flow, year, text in zip(flows, years, row):
            if flow in ("Exports", "Imports") and int(year) >= FIRST:
                out.setdefault((int(year), country), {})[flow.lower()] = need(
                    number(text), f"{country} services {flow} {year}")
    return out


# --- Finance ---------------------------------------------------------------

def equity(raw):
    """US holdings of foreign shares and funds, by the company's nationality, year-end."""
    with zipfile.ZipFile(io.BytesIO(raw["portfolio_holdings.zip"])) as archive:
        text = archive.read("total_equity_data_table.csv").decode("utf-8-sig")
    out = {}
    for row in csv.DictReader(io.StringIO(text)):
        country = canonical(row["cntry_name"])
        for column, value in row.items():
            match = re.fullmatch(r"market_value_(nationality|residence)_(\d{4})", column or "")
            if match and int(match[2]) >= FIRST and (country in SCOPE or country in ("grand total", "united states")):
                out.setdefault((int(match[2]), country), {})[match[1]] = number(value) or 0.0
    return out


DEBT = ("total", "dollar", "euro", "yen", "pound", "own")


def survey_tables(name, data):
    """Rows of the long-term and short-term debt-by-currency tables."""
    found = {}
    if name.endswith(".mht"):
        texts = []
        for part in email.message_from_bytes(data).walk():
            if part.get_content_type() == "text/html":
                page = part.get_payload(decode=True).decode("cp1252", "replace")
                texts.append([[" ".join(html.unescape(re.sub("<[^>]+>", " ", cell)).split())
                               for cell in re.findall(r"<td.*?</td>", row, re.S | re.I)]
                              for row in re.findall(r"<tr.*?</tr>", page, re.S | re.I)])
    else:
        texts = []
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            for member in archive.namelist():
                if member.endswith(".txt"):
                    lines = archive.read(member).decode("cp1252", "replace").splitlines()
                    texts.append([re.split(r"\s{2,}", line.strip()) for line in lines])
    for rows in texts:
        title = re.sub(r"\s+", "", " ".join(" ".join(r) for r in rows[:12])).casefold()
        for term in ("long", "short"):
            if re.search(rf"holdingsofforeign{term}-termdebtsecurities,?bycountryandcurrency", title):
                found.setdefault(term, rows)
    if set(found) != {"long", "short"}:
        raise ValueError(f"{name}: found only {sorted(found)} debt-by-currency tables")
    return found


def debt(raw):
    """{(year, country): {term_currency: amount}} for every issuing country, year-end."""
    out = {}
    for year, name in SURVEYS.items():
        for term, rows in survey_tables(name, raw[name]).items():
            for row in rows:
                cells = [c.strip() for c in row]
                if cells and re.fullmatch(r"\d{5}|", cells[0]) and len(cells) > 1:
                    cells = cells[1:]  # 2007 puts a country code first
                if not cells or cells[0].casefold().startswith("totals by region"):
                    if cells:
                        break
                    continue
                values = [number(c) for c in cells[1:7]]
                if len(values) < 6 or None in values[:5]:
                    continue
                entry = out.setdefault((year, canonical(cells[0])), {})
                if f"{term}_total" in entry:
                    continue
                entry.update({f"{term}_{k}": v or 0.0 for k, v in zip(DEBT, values)})
            if f"{term}_total" not in out.get((year, "total"), {}):
                raise ValueError(f"{name}: no total for {term}-term debt")
    return out


def holdings(raw):
    """Foreign holdings of US securities, by the holder's location, 30 June."""
    rows = list(csv.reader(io.StringIO(raw["shlhistdat.txt"].decode("cp1252")), delimiter="\t"))
    top = next(i for i, r in enumerate(rows) if r and r[0].strip() == "Country code")
    out = {}
    for row in rows[top + 1:]:
        country = canonical(row[1]) if len(row) > 1 else ""
        country = {"total": "grand total"}.get(country, country)
        if country not in SCOPE and country not in ("grand total", "cayman islands"):
            continue
        for date, kind, text in zip(rows[top - 2], rows[top], row):
            match = re.fullmatch(r"Jun-(\d\d)", date.strip())
            if match and kind.strip() == "Total securities" and 2000 + int(match[1]) >= FIRST:
                key = (2000 + int(match[1]), country)
                out[key] = {"holdings": need(number(text), f"{country} holdings {date}")}
    return out


def banks(raw):
    """December positions: banks' own dollar liabilities, and their own claims.

    For the smallest countries Treasury publishes totals only, not the banks' own part.
    Those are kept as `*_unsplit`, so that what is missing can be measured.
    """
    out = {}
    # Column numbers follow the files' own bracketed numbering, after name, code and month.
    for name, columns in (("lb_globl.txt", {"liabilities": 3, "liabilities_unsplit": 1}),
                          ("cb_globl.txt", {"claims": 2, "claims_unsplit": 1, "claims_foreign_currency": 6})):
        for row in csv.reader(io.StringIO(raw[name].decode("cp1252")), delimiter="\t"):
            if len(row) < 10 or not re.fullmatch(r"\d{4}-12", row[2]) or int(row[2][:4]) < FIRST:
                continue
            country = canonical(row[0])
            if country in SCOPE or country == "grand total":
                entry = out.setdefault((int(row[2][:4]), country), {})
                values = {c: number(row[2 + i]) for c, i in columns.items()}
                split = values[next(iter(columns))] is not None
                entry.update({c: v for c, v in values.items()
                              if v is not None and c.endswith("_unsplit") != split})
    return out


TABLES = {"goods": goods, "services": services, "equity": equity, "debt": debt,
          "holdings": holdings, "banks": banks}


def table_csv(rows):
    """One line per year and country. A blank means the source has no figure."""
    columns = []
    for entry in rows.values():
        columns += [c for c in entry if c not in columns]
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["year", "country", *columns])
    for (year, country), entry in sorted(rows.items()):
        writer.writerow([year, country, *(f"{entry[c]:.3f}".rstrip("0").rstrip(".") if c in entry else ""
                                          for c in columns)])
    return out.getvalue()


def read_table(text):
    out = {}
    for row in csv.DictReader(io.StringIO(text)):
        key = (int(row.pop("year")), row.pop("country"))
        out[key] = {c: float(v) for c, v in row.items() if v}
    return out


def checksum(data):
    return hashlib.sha256(data).hexdigest()
