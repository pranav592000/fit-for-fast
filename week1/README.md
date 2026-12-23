# Fit For Fast: data tables

Men's cricket only. Match bowling only: training, nets, sudden jumps and rest days between matches are not measured.

## Rebuild everything

1. Download [all_json.zip](https://cricsheet.org/downloads/all_json.zip) and [player_meta.rda](https://raw.githubusercontent.com/robjhyndman/cricketdata/master/data/player_meta.rda).
2. `pip install pandas pyreadr`
3. `python build.py all_json.zip player_meta.rda data/`
4. `python checks.py data/`

The `analysis` folder holds the first look at spells and at returns after a break. Both use Cricsheet's [tests_json.zip](https://cricsheet.org/downloads/tests_json.zip).

These tables use files downloaded on 23 December 2026, with matches up to 21 December 2026. The build takes about 10 seconds on 4 cores.

## Data dictionary

`bowler_id` and `match_id` are Cricsheet IDs. Always join on them, because names are not unique. "Balls" include wides and no-balls; "legal balls" do not.

| Table | One row is | Columns to know |
| --- | --- | --- |
| bowlers | One fast bowler | birth_date (blank for 23), country, bowling_style |
| bowler_days | One bowler on one match day, all formats | date is estimated; match_start and match_end are exact |
| bowler_matches | One bowler in one Test or other multi-day match (MDM) | date is the match start |
| bowler_innings | One bowler in one bowling innings of those matches | bowling_innings is 1 or 2; innings_legal_balls is the whole team's total |
| test_spells | One spell in a Test | start_over and end_over count from 0; gap_overs is overs since the previous spell in that innings, blank for the first spell |
| bowler_year_peaks | One bowler in one calendar year with 5 or more long matches | peak_7day_balls is the busiest 7 days; age is on the last of those days |

## Rules used

- **Fast bowler:** the main style in cricketdata contains "fast". Plain "medium" bowlers are left out.
- **Dates:** Cricsheet does not say which day a ball was bowled. Balls are placed in order at 90 overs a day, or faster if the match needed it.
- **Spells:** an over joins the current spell if it starts within 3 overs of the bowler's last one. Overs shared by two bowlers are left out. Meal breaks and overnight breaks are not marked in the files.
- **Year of a peak:** a 7-day window belongs to the year of a day on which the bowler bowled. The first analysis also counted late-December balls towards 1 January, which overstated 23 of 1,748 peaks.

## Checked

`checks.py` passes. The overs for Australia v India at Melbourne, 26 December 2024, match the figures on the ESPNcricinfo scorecard.

## Sources

Match data: Cricsheet, Open Data Commons Attribution License. Player details: cricketdata by Rob Hyndman and others, GPL-3.
