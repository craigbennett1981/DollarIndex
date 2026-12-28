"""Holdings by currency, and the rules for joining and leaving. See "Weights" in docs/index-spec.md."""
import datetime

from .countries import EURO, OWN, currency

ENTER, LEAVE = 0.005, 0.004
CUSTODY = {"belgium", "luxembourg", "ireland"}


def add(totals, name, amount):
    if name:
        totals[name] = totals.get(name, 0.0) + amount


def debt_amounts(inputs, year, review, by_location=False):
    """US holdings of foreign debt by the currency it is denominated in."""
    debt, totals = inputs["debt"], {}
    for term in ("long", "short"):
        if by_location:
            for country in {**EURO, **OWN}:
                add(totals, currency(country, review), debt.get((year, country), {}).get(term + "_total", 0))
            continue
        for name, column in (("EUR", "euro"), ("JPY", "yen"), ("GBP", "pound")):
            add(totals, name, debt[year, "total"][f"{term}_{column}"])
        for country, name in OWN.items():
            if name not in ("JPY", "GBP"):
                add(totals, name, debt.get((year, country), {}).get(term + "_own", 0))
    return totals


def financial_amounts(inputs, year, review, options=()):
    """The four parts of cross-border holdings, each {currency: amount}."""
    parts = {"debt": debt_amounts(inputs, year, review, "debt by location" in options),
             "equity": {}, "holdings": {}, "banks": {}}
    basis = "residence" if "equity by location" in options else "nationality"
    claims = "claims_foreign_currency" if "no dollar claims" in options else "claims"
    for country in {**EURO, **OWN}:
        name = currency(country, review)
        add(parts["equity"], name, inputs["equity"].get((year, country), {}).get(basis, 0))
        if "no custody centres" in options and country in CUSTODY:
            continue
        add(parts["holdings"], name, inputs["holdings"].get((year, country), {}).get("holdings", 0))
        bank = inputs["banks"].get((year, country), {})
        add(parts["banks"], name, bank.get("liabilities", 0) + bank.get(claims, 0))
    return parts


def financial_total(parts):
    totals = {}
    for part in parts.values():
        for name, amount in part.items():
            add(totals, name, amount)
    return totals


def choose(history, members):
    """Members after the latest review, given trade shares at each review so far.

    Joining and leaving both take two reviews in a row. The first review has no
    predecessor, so its own shares decide.
    """
    now = history[-1]
    if len(history) == 1:
        return {c for c, w in now.items() if w >= ENTER}
    before = history[-2]
    joins = {c for c, w in now.items() if w >= ENTER and before.get(c, 0) >= ENTER}
    leaves = {c for c in members if now.get(c, 0) < LEAVE and before.get(c, 0) < LEAVE}
    return (members | joins) - leaves


def effective_date(review):
    """The first weekday of September."""
    day = datetime.date(review, 9, 1)
    while day.weekday() > 4:
        day += datetime.timedelta(days=1)
    return day.isoformat()
