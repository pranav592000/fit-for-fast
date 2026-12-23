"""Shared loading, statistics and chart style for the week 3 notebooks."""
import pathlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).parent
DATA, WEEK2, CHARTS = HERE / "../week1/data", HERE / "../week2/results", HERE / "charts"
IDS = {"match_id": str, "bowler_id": str}
BLUE, ORANGE, GREY, INK, MUTED, GRID = "#257de0", "#f47230", "#b8b8b8", "#191919", "#666666", "#e6e6e6"
LONG = ["Test", "MDM"]          # Tests and other multi-day matches
HEAVY = 234                     # balls in 7 days

plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 11, "text.color": INK, "axes.labelcolor": MUTED,
                     "xtick.color": MUTED, "ytick.color": MUTED, "axes.edgecolor": GRID, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.axisbelow": True, "figure.dpi": 110, "savefig.dpi": 160})


def load(name):
    dates = {"bowler_days": ["date", "match_start", "match_end"], "bowlers": ["birth_date"]}.get(name, ["date"])
    return pd.read_csv(DATA / f"{name}.csv", dtype=IDS, parse_dates=dates)


def add_competition(days):
    e = days.event.fillna("")
    names = ["Tests", "County Championship", "Sheffield Shield", "Plunket Shield"]
    tests = [days.match_type == "Test"] + [e.str.contains(n) for n in names[1:]]
    return days.assign(competition=np.select(tests, names, "Other"))


def year_peaks(days, long_only=None, date="date"):
    """Busiest 7 days per bowler per year, for years with 5+ long matches.
    date='match_start' or 'match_end' puts every ball on that day: the two extreme cases."""
    daily = days.groupby(["bowler_id", date]).balls.sum().reset_index().set_index(date)
    r = daily.groupby("bowler_id").balls.rolling("7D").sum().reset_index()
    r["year"] = r[date].dt.year
    p = r.loc[r.groupby(["bowler_id", "year"]).balls.idxmax()].rename(columns={"balls": "peak", date: "peak_date"})
    lm = days[days.match_type.isin(LONG)].groupby(["bowler_id", "match_id"])[date].min().dt.year.rename("year").reset_index()
    n = lm.groupby(["bowler_id", "year"]).size().rename("long_matches").reset_index()
    return p.merge(n[n.long_matches >= 5]).assign(heavy=lambda x: x.peak >= HEAVY)


def bootstrap(df, stat, times=1000, seed=0):
    """95% range for stat(df), resampling whole bowlers because each appears in several years."""
    rng, groups = np.random.default_rng(seed), [g for _, g in df.groupby("bowler_id")]
    draws = [stat(pd.concat([groups[j] for j in rng.integers(0, len(groups), len(groups))])) for _ in range(times)]
    return np.percentile(draws, [2.5, 97.5]).round(1)


def finish(fig, title, note, file):
    """Finding as the title, caveat as the footnote."""
    fig.suptitle(title, x=0.02, y=0.98, ha="left", fontsize=14, fontweight="bold")
    fig.text(0.02, 0.02, note, fontsize=9, color=MUTED, ha="left", va="bottom")
    fig.savefig(CHARTS / file, facecolor="white")
    plt.show()
