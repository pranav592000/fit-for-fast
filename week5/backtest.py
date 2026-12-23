"""Test the planner: build ranges on matches up to 2024, then check them on 2025 and 2026.
Run: python backtest.py ../week1/data/bowler_innings.csv"""
import sys
import pandas as pd
i = pd.read_csv(sys.argv[1], dtype={"match_id": str, "bowler_id": str}, parse_dates=["date"])
i["overs"], i["opp"] = i.legal_balls / 6, i.innings_legal_balls / 6
i["length"] = pd.cut(i.opp, [0, 80, 120, 999], labels=["short", "normal", "long"])
old, new = i[i.date.dt.year <= 2024], i[i.date.dt.year >= 2025].copy()
fmt = ["match_type", "bowling_innings"]
def ranges(d, by):
    return d.groupby(by, observed=True).overs.quantile([.1, .9]).unstack().set_axis(["low", "high"], axis=1).join(d.groupby(by, observed=True).size().rename("n")).reset_index()
own = ranges(old, ["bowler_id"] + fmt)
ok = own.groupby(["bowler_id", "match_type"]).n.agg(["size", "min"]).query("size == 2 and min >= 10").index
own = own.set_index(["bowler_id", "match_type"]).loc[lambda x: x.index.isin(ok)].reset_index()
rows = []
def score(name, d):
    inside = d.overs.between(d.low, d.high)
    # interval score: width plus a penalty for each miss; lower is better
    s = (d.high - d.low) + 10 * (d.low - d.overs).clip(lower=0) + 10 * (d.overs - d.high).clip(lower=0)
    for t, g in d.groupby("match_type"):
        k = g.index; rows.append([name, t, len(g), 100 * inside[k].mean(), (g.high - g.low).mean(), s[k].mean()])
key = ["match_id", "bowler_id"] + fmt
a = new.merge(ranges(old, fmt), on=fmt); b = new.merge(ranges(old, fmt + ["length"]), on=fmt + ["length"]); c = new.merge(own, on=["bowler_id"] + fmt)
score("All bowlers", a); score("All bowlers, by innings length", b)
same = c[key]; score("Own range (bowlers with 10+ innings)", c); score("All bowlers, same innings as own range", a.merge(same)); score("By innings length, same innings as own range", b.merge(same))
r = pd.DataFrame(rows, columns=["range used", "match_type", "innings tested", "% inside range", "average width, overs", "score (lower is better)"]).round(1)
print(r.sort_values(["match_type", "range used"]).to_string(index=False)); r.to_csv("backtest_results.csv", index=False)
