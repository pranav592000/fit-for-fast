"""Build every table for the fast bowler workload project with one command.

    python build.py all_json.zip player_meta.rda data/

all_json.zip     https://cricsheet.org/downloads/all_json.zip
player_meta.rda  https://github.com/robjhyndman/cricketdata (data/player_meta.rda)
Needs: pandas, pyreadr
"""
import csv, json, os, sys, zipfile
from collections import Counter
from multiprocessing import Pool

import pandas as pd
import pyreadr

LONG = {"Test", "MDM"}      # Tests and other multi-day matches
SPELL_GAP = 3               # same spell if the next over starts within 3 overs of the last
BALLS_PER_DAY = 540         # 90 overs, used to place balls on match days


def read_bowlers(path):
    """Male and female players are both listed; the match filter keeps men only."""
    p = pyreadr.read_r(path)["player_meta"].drop_duplicates("cricsheet_id")
    main_style = p.bowling_style.fillna("").str.lower().str.split(",").str[0]
    p = p[main_style.str.contains("fast")].copy()
    p["name"] = p.unique_name.fillna(p.full_name)
    return p.rename(columns={"cricsheet_id": "bowler_id", "dob": "birth_date"})[
        ["bowler_id", "name", "country", "birth_date", "bowling_style"]]


def parse_match(m, mid, fast):
    i = m["info"]
    ids, dates, fmt = i["registry"]["people"], i["dates"], i["match_type"]
    event = i.get("event", {}).get("name", "") if isinstance(i.get("event"), dict) else ""
    innings = [x for x in m.get("innings", []) if not x.get("super_over")]
    total = sum(len(o["deliveries"]) for x in innings for o in x.get("overs", []))
    if not total:
        return [], [], []
    rate = max(BALLS_PER_DAY, total / len(dates)) if len(dates) > 1 else float("inf")
    day_balls, day_legal, seen, k = Counter(), Counter(), Counter(), 0
    inn_rows, spell_rows = [], []
    for q, x in enumerate(innings):
        opp = x["team"]
        team = next(t for t in i["teams"] if t != opp)
        seen[opp] += 1
        balls, legal, inn_legal, last = Counter(), Counter(), 0, {}
        for over_no, o in enumerate(x.get("overs", [])):
            for d in o["deliveries"]:
                b, e = ids.get(d["bowler"]), d.get("extras", {})
                ok = "wides" not in e and "noballs" not in e
                key = (min(int(k // rate), len(dates) - 1), team, opp, b)
                k += 1
                day_balls[key] += 1; day_legal[key] += ok
                balls[b] += 1; legal[b] += ok; inn_legal += ok
            names = {d["bowler"] for d in o["deliveries"]}
            b = ids.get(o["deliveries"][0]["bowler"])
            if fmt == "Test" and len(names) == 1 and b in fast:
                s = last.get(b)
                if s and over_no - s["end_over"] <= SPELL_GAP:
                    s["overs"] += 1; s["end_over"] = over_no
                else:
                    n = dict(match_id=mid, date=dates[0], bowler_id=b, match_innings=q + 1,
                             spell=s["spell"] + 1 if s else 1, start_over=over_no, end_over=over_no,
                             overs=1, gap_overs=over_no - s["end_over"] - 1 if s else None)
                    last[b] = n; spell_rows.append(n)
        if fmt in LONG:
            inn_rows += [(mid, dates[0], fmt, b, seen[opp], legal[b], balls[b], inn_legal)
                         for b in balls if b in fast]
    days = [(mid, dates[dy], dates[0], dates[-1], fmt, event, t, op, b, n, day_legal[dy, t, op, b])
            for (dy, t, op, b), n in day_balls.items() if b in fast]
    return days, inn_rows, spell_rows


def work(args):
    path, names, fast = args
    z, out = zipfile.ZipFile(path), ([], [], [])
    for n in names:
        m = json.loads(z.read(n))
        if m["info"]["gender"] == "male":
            for a, b in zip(out, parse_match(m, os.path.basename(n)[:-5], fast)):
                a.extend(b)
    return out


def year_peaks(days, bowlers):
    """Busiest 7 days per bowler per calendar year, for years with 5+ long matches."""
    d = days.assign(date=pd.to_datetime(days.date))
    daily = d.groupby(["bowler_id", "date"]).balls.sum().reset_index().set_index("date")
    r = daily.groupby("bowler_id").balls.rolling("7D").sum().rename("peak_7day_balls").reset_index()
    r["year"] = r.date.dt.year
    peak = r.loc[r.groupby(["bowler_id", "year"]).peak_7day_balls.idxmax()]
    long = d[d.match_type.isin(LONG)].groupby(["bowler_id", "match_id"]).date.min().dt.year.rename("year").reset_index()
    n = long.groupby(["bowler_id", "year"]).size().rename("long_matches").reset_index()
    tot = daily.reset_index().assign(year=lambda x: x.date.dt.year).groupby(["bowler_id", "year"]).balls.sum().rename("balls_in_year").reset_index()
    p = peak.merge(n[n.long_matches >= 5]).merge(tot).merge(bowlers[["bowler_id", "name", "birth_date"]])
    p["age"] = ((p.date - pd.to_datetime(p.birth_date)).dt.days / 365.25).round(1)
    return p.rename(columns={"date": "peak_window_end"})[
        ["bowler_id", "name", "year", "age", "peak_window_end", "peak_7day_balls", "long_matches", "balls_in_year"]]


def main(zip_path, meta_path, out):
    os.makedirs(out, exist_ok=True)
    bowlers = read_bowlers(meta_path)
    fast = set(bowlers.bowler_id)
    names = [n for n in zipfile.ZipFile(zip_path).namelist() if n.endswith(".json")]
    cpu = os.cpu_count() or 1
    with Pool(cpu) as pool:
        parts = pool.map(work, [(zip_path, names[i::cpu * 4], fast) for i in range(cpu * 4)], chunksize=1)
    days, inn, spells = ([r for p in parts for r in p[j]] for j in range(3))
    days = pd.DataFrame(days, columns="match_id date match_start match_end match_type event team opp bowler_id balls legal_balls".split())
    inn = pd.DataFrame(inn, columns="match_id date match_type bowler_id bowling_innings legal_balls balls innings_legal_balls".split())
    spells = pd.DataFrame(spells).astype({"gap_overs": "Int64"})
    matches = days[days.match_type.isin(LONG)].groupby(["match_id", "bowler_id"], as_index=False).agg(
        date=("match_start", "first"), match_end=("match_end", "first"), match_type=("match_type", "first"), event=("event", "first"),
        team=("team", "first"), opp=("opp", "first"), balls=("balls", "sum"), legal_balls=("legal_balls", "sum"))
    bowlers = bowlers[bowlers.bowler_id.isin(days.bowler_id)]
    tables = dict(bowlers=bowlers.sort_values("bowler_id"), bowler_days=days.sort_values(["date", "match_id", "bowler_id"]),
                  bowler_matches=matches.sort_values(["date", "match_id", "bowler_id"]),
                  bowler_innings=inn.sort_values(["date", "match_id", "bowling_innings", "bowler_id"]),
                  test_spells=spells.sort_values(["date", "match_id", "match_innings", "bowler_id", "spell"]),
                  bowler_year_peaks=year_peaks(days, bowlers))
    for name, t in tables.items():
        t.to_csv(os.path.join(out, name + ".csv"), index=False, quoting=csv.QUOTE_MINIMAL)
        print(f"{name}: {len(t):,} rows")


if __name__ == "__main__":
    main(*sys.argv[1:4])
