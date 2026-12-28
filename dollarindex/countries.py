"""Which currency each country uses, and how the sources spell its name."""
import re

# Year each country began using the euro. Members since 1999 or 2001 predate our data.
EURO = {
    "austria": 1999, "belgium": 1999, "finland": 1999, "france": 1999, "germany": 1999,
    "greece": 2001, "ireland": 1999, "italy": 1999, "luxembourg": 1999, "netherlands": 1999,
    "portugal": 1999, "spain": 1999, "slovenia": 2007, "cyprus": 2008, "malta": 2008,
    "slovakia": 2009, "estonia": 2011, "latvia": 2014, "lithuania": 2015, "croatia": 2023,
    "bulgaria": 2026,
}
# Currencies with an approved daily rate: the ECB's, or for Taiwan and Vietnam a central bank's.
OWN = {
    "australia": "AUD", "brazil": "BRL", "canada": "CAD", "china": "CNY", "czech republic": "CZK",
    "denmark": "DKK", "hong kong": "HKD", "hungary": "HUF", "iceland": "ISK", "india": "INR",
    "indonesia": "IDR", "israel": "ILS", "japan": "JPY", "malaysia": "MYR", "mexico": "MXN",
    "new zealand": "NZD", "norway": "NOK", "philippines": "PHP", "poland": "PLN",
    "romania": "RON", "singapore": "SGD", "south africa": "ZAR", "south korea": "KRW",
    "sweden": "SEK", "switzerland": "CHF", "thailand": "THB", "turkey": "TRY",
    "united kingdom": "GBP", "taiwan": "TWD", "vietnam": "VND",
}
# The first review a currency can join, if its rate starts after 2011.
FIRST_REVIEW = {"VND": 2021}
# In the Fed's index but without an approved daily rate, so left out of ours.
UNCOVERED = {
    "argentina": "ARS", "chile": "CLP", "colombia": "COP", "russia": "RUB",
    "saudi arabia": "SAR",
}
NAMES = {
    "AUD": "Australian dollar", "BRL": "Brazilian real", "CAD": "Canadian dollar", "CHF": "Swiss franc",
    "CNY": "Chinese yuan", "CZK": "Czech koruna", "DKK": "Danish krone", "EUR": "Euro", "GBP": "British pound",
    "HKD": "Hong Kong dollar", "HUF": "Hungarian forint", "IDR": "Indonesian rupiah", "ILS": "Israeli shekel",
    "INR": "Indian rupee", "ISK": "Icelandic krona", "JPY": "Japanese yen", "KRW": "Korean won",
    "MXN": "Mexican peso", "MYR": "Malaysian ringgit", "NOK": "Norwegian krone", "NZD": "New Zealand dollar",
    "PHP": "Philippine peso", "PLN": "Polish zloty", "RON": "Romanian leu", "SEK": "Swedish krona",
    "SGD": "Singapore dollar", "THB": "Thai baht", "TRY": "Turkish lira", "TWD": "Taiwan dollar",
    "VND": "Vietnamese dong",
    "ZAR": "South African rand",
}
ALIASES = {
    "china, mainland": "china", "korea, south": "south korea", "korea": "south korea",
    "hong kong s.a.r.": "hong kong", "turkiye": "turkey", "türkiye": "turkey",
    "slovak republic": "slovakia", "czechia": "czech republic",
    "germany, federal republic of": "germany", "germany (federal republic of germany)": "germany",
}
SCOPE = {**{c: "EUR" for c in EURO}, **OWN, **UNCOVERED}


def canonical(name):
    """Lower case, without footnote marks such as '(1)' or '1'."""
    name = re.sub(r"\s*(\(\d+\)|\d+|\*)$", "", " ".join(name.split())).casefold()
    return ALIASES.get(name, name)


def currency(country, year):
    """The country's currency in `year`, or None if it was outside the index at that review."""
    if country in EURO:
        return "EUR" if year >= EURO[country] else None
    name = OWN.get(country)
    return name if year >= FIRST_REVIEW.get(name, 0) else None
