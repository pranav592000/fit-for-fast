<img src="dashboard/logo/fff-with-name-white-background.png" alt="Fit For Fast" width="300">

# Fit For Fast

**How much do fast bowlers really bowl, and what should a coach plan for?**

Fit For Fast means being fit for fast bowling. It uses public ball-by-ball records to show match workloads for 422 regular men's fast bowlers. The project turns them into a match planner and guides to spells and rest.

**Main finding:** out of 100 playing years by under-23 bowlers, 69 had a week of 234 or more balls. For bowlers aged 30 and over it was 79. In an English county study, back stress fractures were most common at ages 18 to 22.

Match bowling only. Training, nets, sudden jumps and rest days between matches are not included. It shows what matches demanded, not how much bowling is safe, and it does not predict injuries.

![Playing years with a heavy week, by age](age_bars.png)

## See it

[![The Fit For Fast dashboard](images/dashboard.png)](https://pranav592000.github.io/fit-for-fast/)

- **[Live dashboard](https://pranav592000.github.io/fit-for-fast/):** filters, rankings, a bowler lookup and a match planner (`dashboard/`)
- **[Animated showcase](https://pranav592000.github.io/fit-for-fast/showcase/):** the idea in one page (`showcase/`)
- **[Power BI version](https://github.com/pranav592000/power-bi-fff):** the same results as a Power BI report
- **Reports:** [project summary](docs/project-summary.pdf) and [coach report](docs/coach-report.pdf)

## What is here

| Folder | What it does | Tools |
| --- | --- | --- |
| week1 | Builds six tables from 18,845 matches, with checks | Python |
| week2 | Data checks and the four measures | SQL (DuckDB) |
| week3 | Answers five questions, one notebook each | pandas, matplotlib |
| week5 | Tests the planner on 2025 and 2026 matches | pandas |
| dashboard | Interactive page: filters, rankings, bowler lookup, planner, spell and rest guides | HTML, JavaScript |
| showcase | Animated page that explains the idea | HTML, CSS, JavaScript |
| workbook | The main tables in one Excel file, ready for Tableau or Power BI | openpyxl |
| docs | Project summary, coach report, demo script and Tableau steps | |

## Run it all

1. `pip install -r requirements.txt`
2. Put [all_json.zip](https://cricsheet.org/downloads/all_json.zip) and [player_meta.rda](https://raw.githubusercontent.com/robjhyndman/cricketdata/master/data/player_meta.rda) in `raw/`.
3. `bash run_all.sh`
4. `cd dashboard && python -m http.server`, then open http://localhost:8000

New downloads include newer matches, so a few "expected" values in the checks will change.

## Three decisions worth knowing

- **The planner uses one range for everyone.** A bowler's own past range held only 71% of their new Test innings. The shared range, split by how long the opposition batted, held 86% of the same innings.
- **Dates are estimated.** The files do not say which day a ball was bowled, so key results are repeated with every ball on the first and last day.
- **Competitions are compared separately.** County matches start in 2014 and Sheffield Shield matches in 2018, so a mixed trend would mislead.

## Limits

There are no injury records, no Ranji Trophy matches and no training data. The spell, rest and practice ranges have not been reviewed by a coach or physio.

## Sources

Matches: [Cricsheet](https://cricsheet.org), Open Data Commons Attribution License. Birth dates and styles: [cricketdata](https://github.com/robjhyndman/cricketdata), GPL-3. Risk level: [English county fast bowler study](https://pmc.ncbi.nlm.nih.gov/articles/PMC6540320).
