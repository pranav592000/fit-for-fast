"""Write the two data files the dashboard reads.  Run weeks 1 and 2 first:  python make_data.py"""
import json, pathlib
import pandas as pd
H = pathlib.Path(__file__).parent; D = H / "../week1/data"; ID = {"match_id": str, "bowler_id": str}
rd = lambda n, **k: pd.read_csv(D / f"{n}.csv", dtype=ID, **k)

# 1. One line per regular bowler: every match day as [days since 1 Jan 2001, balls]
peaks, who = rd("bowler_year_peaks"), rd("bowlers").set_index("bowler_id")
days = rd("bowler_days", parse_dates=["date"]); days = days[days.bowler_id.isin(peaks.bowler_id)]
g = days.groupby(["bowler_id", "date"]).balls.sum().reset_index()
# Full names from cricketdata's player_meta, so the search finds "Jasprit Bumrah" as well as "JJ Bumrah"
full = pd.read_csv(H / "full_names.csv", dtype=str).set_index("bowler_id").full_name
g["n"] = (g.date - pd.Timestamp("2001-01-01")).dt.days
rows = []
for b, x in g.groupby("bowler_id"):
    rows.append({"id": b, "name": who.name[b], "full": full.get(b, ""), "country": who.country[b] if isinstance(who.country[b], str) else "", "days": x[["n", "balls"]].values.tolist()})
rows.sort(key=lambda r: r["name"])
(H / "bowlers.json").write_text("[\n" + ",\n".join(json.dumps(r, separators=(",", ":"), ensure_ascii=False) for r in rows) + "\n]")

# One line per bowler-year, for the filters and rankings
age = pd.read_csv(H / "../week2/results/bowler_years.csv", dtype=ID)
# "certain" = balls from matches that fit wholly inside the 7 days, so the estimated dates cannot change them
al = rd("bowler_days", parse_dates=["date", "match_start", "match_end"])
al = al.groupby(["bowler_id", "match_id"]).agg(s=("match_start", "first"), e=("match_end", "first"), balls=("balls", "sum")).reset_index()
j = age[["bowler_id", "year", "peak_window_end"]].assign(end=pd.to_datetime(age.peak_window_end)).merge(al, on="bowler_id")
j = j[(j.e <= j.end) & (j.s >= j.end - pd.Timedelta(days=6))].groupby(["bowler_id", "year"]).balls.sum()
age["certain"] = [int(j.get((a, b), 0)) for a, b in zip(age.bowler_id, age.year)]
yrs = [{"id": r.bowler_id, "name": r["name"], "country": r.country if isinstance(r.country, str) else "Not known", "year": int(r.year),
        "age": None if pd.isna(r.age) else round(float(r.age), 2), "matches": int(r.long_matches), "end": r.peak_window_end, "balls": int(r.peak_7day_balls), "certain": int(r.certain)}
       for _, r in age.sort_values(["peak_7day_balls", "name"], ascending=[False, True]).iterrows()]
(H / "bowler_years.json").write_text("[\n" + ",\n".join(json.dumps(r, separators=(",", ":"), ensure_ascii=False) for r in yrs) + "\n]")

# 2. The summary numbers behind the other charts
import sys; sys.path.insert(0, str(H / "../week3"))
from common import add_competition, year_peaks, load
d = add_competition(load("bowler_days")); d = d[d.date.dt.year >= 2015]
trend = {}
for c in ["Tests", "County Championship"]:
    p = year_peaks(d[d.competition == c]).groupby("year").heavy.agg(["mean", "size"])
    trend[c] = [[int(y), round(100 * r["mean"], 1), int(r["size"])] for y, r in p.iterrows()]
i = rd("bowler_innings"); i["o"] = i.legal_balls / 6
def rng(x): return [round(float(v), 1) for v in x.o.quantile([.1, .5, .9])] + [len(x)]
i["len"] = pd.cut(i.innings_legal_balls / 6, [0, 80, 120, 999], labels=["short", "normal", "long"]).astype(str)
plan = {f"{t}-{k}-{l}": rng(x) for (t, k, l), x in i.groupby(["match_type", "bowling_innings", "len"])}
t = i[i.match_type == "Test"].copy(); names = ["Up to 40", "40-60", "60-80", "80-100", "100-120", "120-150", "Over 150"]
t["bin"] = pd.cut(t.innings_legal_balls / 6, [0, 40, 60, 80, 100, 120, 150, 999], labels=names)
length = [[n] + rng(t[t.bin == n]) for n in names]
s = rd("test_spells").overs.clip(upper=10).value_counts(normalize=True).sort_index()
td = load("bowler_days").query("match_type == 'Test'")
q = year_peaks(td).merge(td.groupby("bowler_id").team.agg(lambda x: x.mode()[0]).reset_index()).groupby("team").heavy.agg(["mean", "size"]).query("size >= 30").sort_values("mean", ascending=False)
out = dict(trend=trend, plan=plan, length=length, spells=[[int(k), round(100 * v, 1)] for k, v in s.items()],
           teams=[[k, round(100 * r["mean"], 1), int(r["size"])] for k, r in q.iterrows()])
(H / "summary.json").write_text(json.dumps(out, indent=0))
print(len(rows), "bowlers;", (H / "bowlers.json").stat().st_size // 1024, "KB"); print(json.dumps(out)[:1800])
