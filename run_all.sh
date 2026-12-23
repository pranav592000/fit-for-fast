#!/usr/bin/env bash
# Rebuild every table, result, chart and dashboard file from the two raw downloads.
set -euo pipefail
cd "$(dirname "$0")"
python week1/build.py raw/all_json.zip raw/player_meta.rda week1/data
python week1/checks.py week1/data
python week2/run.py week1/data week2/results
python week3/run_notebooks.py
(cd week5 && python backtest.py ../week1/data/bowler_innings.csv)
python dashboard/make_data.py
python workbook/make_workbook.py
