"""Run every SQL file in order and save the results.

    pip install duckdb
    python run.py ../week1/data results
"""
import pathlib, sys
import duckdb

data, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
con = duckdb.connect()
for f in sorted((pathlib.Path(__file__).parent / "sql").glob("*.sql")):
    con.execute(f.read_text().replace("{data}", data.as_posix()))
for view in ["quality_checks", "coverage", "bowler_years", "heavy_summary", "range_all_bowlers",
             "range_by_innings_length", "range_per_bowler", "confirm"]:
    order = " ORDER BY name, bowler_id, year" if view == "bowler_years" else ""
    con.execute(f"COPY (SELECT * FROM {view}{order}) TO '{(out / view).as_posix()}.csv' (HEADER)")
for view in ["quality_checks", "heavy_summary", "range_all_bowlers", "range_by_innings_length", "confirm"]:
    print("\n" + view); [print("  ", *r, sep=" | ") for r in con.execute(f"SELECT * FROM {view}").fetchall()]
failed = con.execute("SELECT (SELECT count(*) FROM quality_checks WHERE rule = 'must be 0' AND problems > 0)"
                     " + (SELECT count(*) FROM confirm WHERE sql_result <> expected)").fetchone()[0]
print("\nAll checks passed" if not failed else f"\n{failed} checks FAILED")
sys.exit(failed > 0)
