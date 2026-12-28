"""The big moments on the main chart: where the dollar turned, and what was happening then. Design: docs/index-spec.md.

The dates come from the index by a fixed rule. Only the notes are written by hand. They never say why the dollar turned.
"""
TURN = 8.0  # percent the index must move back from a high or a low before it counts as a turning point
NEAR = 31  # days: a note's events and sources must be this close to the turning point

FED = "https://www.federalreserve.gov/newsevents/pressreleases/monetary"
NOTES = {  # date of the turning point: (what was happening, [(source, its day or month, address)])
    "2011-07-26": ("The US was a week from running out of legal room to borrow, which the Treasury expected on 2 August.",
                   [("US Treasury", "2011-07-01", "https://home.treasury.gov/news/press-releases/tg1225")]),
    "2016-12-28": ("Two weeks earlier the Fed had raised its interest rate, to between 0.5% and 0.75%. It expected further rises to be gradual.",
                   [("Federal Reserve", "2016-12-14", FED + "20161214a.htm")]),
    "2018-02-01": ("The IMF had just reported the broadest upturn in world growth since 2010, and raised its forecast for 2018 to 3.9%.",
                   [("IMF", "2018-01", "https://www.imf.org/en/publications/weo/issues/2018/01/11/world-economic-outlook-update-january-2018")]),
    "2020-03-23": ("The Covid-19 pandemic was spreading. That day the Fed said it would buy as many government bonds as needed to keep markets working.",
                   [("Federal Reserve", "2020-03-23", FED + "20200323b.htm")]),
    "2021-06-01": ("The Fed was holding its interest rate close to zero and buying at least $120 billion of bonds a month.",
                   [("Federal Reserve", "2021-06-16", FED + "20210616a.htm")]),
    "2022-09-27": ("The Fed had raised its interest rate to between 3% and 3.25% six days earlier. The next day, the Bank of England "
                   "stepped in to steady the market for UK government bonds.",
                   [("Federal Reserve", "2022-09-21", FED + "20220921a.htm"),
                    ("Bank of England", "2022-09-28", "https://www.bankofengland.co.uk/news/2022/september/bank-of-england-announces-gilt-market-operation")]),
    "2023-07-14": ("Two days earlier, US inflation was reported at 3.0%, the lowest since March 2021.",
                   [("US Bureau of Labor Statistics", "2023-07-12", "https://www.bls.gov/news.release/archives/cpi_07122023.htm")]),
    "2025-01-13": ("In December the Fed had cut its interest rate, but its officials expected fewer cuts in 2025 than they had in September.",
                   [("Federal Reserve", "2024-12-18", FED + "20241218a.htm"),
                    ("its projections", "2024-12-18", "https://www.federalreserve.gov/monetarypolicy/fomcprojtabl20241218.htm")]),
    # Not yet a turning point on 24 December 2026, when the index was 7.3% above it. It appears by itself if that reaches 8%.
    "2026-01-29": ("The day before, the Fed had held its interest rate at between 3.5% and 3.75%. Two of its voters wanted a cut.",
                   [("Federal Reserve", "2026-01-28", FED + "20260128a.htm")]),
}


def turns(values, size=TURN):
    """Turning points, oldest first: [(position, whether it is a high)].

    A high counts once the index has fallen `size` percent from it, and a low once it has risen as much.
    The latest high or low is left out until then, so nothing marked is taken back later.
    """
    found, high, low, rising = [], 0, 0, None
    for i, value in enumerate(values):
        if value > values[high]:
            high = i
        if value < values[low]:
            low = i
        if rising is not False and value <= values[high] * (1 - size / 100):
            found.append((high, True))
            low, rising = i, False
        elif rising is not True and value >= values[low] * (1 + size / 100):
            found.append((low, False))
            high, rising = i, True
    return found
