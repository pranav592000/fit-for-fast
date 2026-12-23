# Fit For Fast week 2: checks and measures in SQL

Everything here covers men's match bowling only. It does not measure training, injuries or how much bowling is safe.

## Run it

1. `pip install duckdb`
2. From this folder: `python run.py ../week1/data results`

It takes about a second and ends with "All checks passed". DuckDB runs SQL directly on files, so no database server is needed.

## What each query does

### 01_load.sql: read the tables
Loads the six week 1 tables. IDs are read as text, because an ID like `003d49e6` could otherwise be mistaken for a number.

**If asked "why name the types?"** Automatic guessing can silently change an ID, and then joins miss rows.

### 02_quality_checks.sql: can the data be trusted?
Counts problems: duplicates, bowling days with no matching bowler, dates outside a match, and totals that don't add up. It also counts matches per year and competition.

- `ANTI JOIN` keeps rows that have **no** match in the other table, so it finds orphans.
- `IS DISTINCT FROM` compares values safely when one is blank. A plain `<>` would skip those rows.

### 03_seven_day_balls.sql: measure 1
Adds up each bowler's balls for a day and the 6 days before it.

- `PARTITION BY bowler_id` restarts the sum for each bowler.
- `RANGE BETWEEN INTERVAL 6 DAYS PRECEDING` looks back 6 **calendar days**. `ROWS 6 PRECEDING` would look back 6 **bowling days**, which could span months.

**This is the query to know best.** The difference between `RANGE` and `ROWS` is a good interview talking point.

### 04_heavy_weeks.sql: measure 2
Finds each bowler's busiest 7 days in each year, then marks it heavy (234+ balls) or very heavy (294+).

- `HAVING count(*) >= 5` keeps bowlers with 5 or more long matches that year.
- `QUALIFY row_number() ... = 1` keeps only the busiest window for each bowler and year.

### 05_innings_overs.sql: measure 3
Turns legal balls into overs, and labels the opposition's innings short (up to 80 overs), normal (over 80, up to 120) or long (over 120). These cut-offs are a choice made for this project.

19.5 here means 19 and a half overs, which a scorecard writes as 19.3.

### 06_typical_range.sql: measure 4
Finds the 10th percentile, the middle value and the 90th percentile of overs. The planner in week 5 will read `range_per_bowler`.

A bowler gets their own range only with 10 or more innings in both the first and second innings. Otherwise they get the figures for all bowlers, and `based_on` says so.

**If asked "why not the minimum and maximum?"** One innings cut short by injury, or one marathon, would set the range.

### 07_confirm.sql: does it match?
Compares the SQL with the week 1 results, which were calculated separately in Python. All 1,748 peaks agree.

## What came out

| Result | Value |
| --- | --- |
| Bowler-years checked | 1,748, from 422 bowlers |
| Reached 234+ balls in 7 days | 74.9% |
| Reached 294+ balls in 7 days | 35.4% |

Overs per innings in Tests:

| Opposition's innings | First bowling innings: typical range (median) | Second: typical range (median) |
| --- | --- | --- |
| Short, up to 80 overs | 6 to 19 (13) | 3 to 17 (10) |
| Normal, 80 to 120 overs | 12 to 27 (21) | 9 to 24 (17) |
| Long, over 120 overs | 18 to 34 (27) | 13 to 34 (25) |

## Watch out in week 3

Coverage changes over time, so a yearly trend can mislead:

- County Championship matches start in 2014, and there are none for 2020.
- Sheffield Shield matches start in 2018.
- The number of Tests also varies, from 22 in 2020 to 50 in 2024.

Compare years within one competition at a time. `results/coverage.csv` has the full list.
