"""Check the built tables:  python checks.py data/ [folder with the first analysis's tables]"""
import sys
import pandas as pd
d = sys.argv[1]
ID = {"match_id": str}
T = {n: pd.read_csv(f"{d}/{n}.csv", dtype=ID) for n in "bowlers bowler_days bowler_matches bowler_innings test_spells bowler_year_peaks".split()}
bad = 0
def check(name, ok, note=""):
    global bad; bad += not ok
    print("PASS" if ok else "FAIL", name, note)
KEYS = dict(bowlers=["bowler_id"], bowler_days=["match_id", "date", "bowler_id"], bowler_matches=["match_id", "bowler_id"],
            bowler_innings=["match_id", "bowling_innings", "bowler_id"], test_spells=["match_id", "match_innings", "bowler_id", "spell"],
            bowler_year_peaks=["bowler_id", "year"])
for n, k in KEYS.items():
    check(f"{n}: one row per {', '.join(k)}", not T[n].duplicated(k).any() and not T[n][k].isna().any().any())
days, mt, inn, sp, pk, bw = (T[n] for n in ["bowler_days", "bowler_matches", "bowler_innings", "test_spells", "bowler_year_peaks", "bowlers"])
check("every bowler has a row in bowlers", days.bowler_id.isin(bw.bowler_id).all())
k = ["match_id", "bowler_id"]
a, b = mt.set_index(k).balls.sort_index(), inn.groupby(k).balls.sum().sort_index()
check("innings balls add up to match balls", a.equals(b))
check("legal balls never exceed balls", (days.legal_balls <= days.balls).all())
check("each day falls inside its match", ((days.date >= days.match_start) & (days.date <= days.match_end)).all())
print("INFO birth date missing for", int(bw.birth_date.isna().sum()), "of", len(bw), "bowlers;", int(pk.age.isna().sum()), "of", len(pk), "bowler-years")
print(f"INFO bowler-years at 234+ balls in 7 days: {(pk.peak_7day_balls >= 234).mean():.1%}")
for how in ("match_start", "match_end"):        # worst cases for the estimated dates
    x = days.assign(date=pd.to_datetime(days[how])).groupby(["bowler_id", "date"]).balls.sum().reset_index().set_index("date")
    r = x.groupby("bowler_id").balls.rolling("7D").sum().reset_index(); r["year"] = r.date.dt.year
    n = mt.assign(year=pd.to_datetime(mt[{"match_start": "date", "match_end": "match_end"}[how]]).dt.year).groupby(["bowler_id", "year"]).size()
    p = r.groupby(["bowler_id", "year"]).balls.max(); p = p[n.reindex(p.index).fillna(0) >= 5]
    print(f"INFO   if every ball were on the {how.replace('match_', '')} day: {(p >= 234).mean():.1%}")
if len(sys.argv) > 2:
    o = sys.argv[2]
    om = pd.read_csv(f"{o}/fast_bowler_matches.csv", dtype=ID).set_index(k).balls.sort_index()
    check("match balls equal the first analysis", a.equals(om), f"({len(a):,} rows)")
    op = pd.read_csv(f"{o}/bowler_year_peaks.csv").rename(columns={"cricsheet_id": "bowler_id"})
    j = op.merge(pk, on=["bowler_id", "year"], how="outer", suffixes=("_old", "_new"), indicator=True)
    check("same bowler-years as the first analysis", (j._merge == "both").all(), f"({len(j):,})")
    diff = j[j.peak_7day_balls_old != j.peak_7day_balls_new]
    # The first analysis let balls bowled in late December count as the next year's peak on 1 January.
    check("7-day peaks match, apart from the known 1 January fix", diff.peak_window_end_old.str.endswith("-01-01").all(), f"({len(diff)} corrected)")
sys.exit(bad > 0)
