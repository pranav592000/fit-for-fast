-- Load the six week 1 tables. IDs are read as text so none are mistaken for numbers.
CREATE OR REPLACE TABLE bowlers AS
SELECT * FROM read_csv('{data}/bowlers.csv', types = {'bowler_id': 'VARCHAR', 'birth_date': 'DATE'});
CREATE OR REPLACE TABLE bowler_days AS
SELECT * FROM read_csv('{data}/bowler_days.csv', types = {'match_id': 'VARCHAR', 'bowler_id': 'VARCHAR', 'date': 'DATE', 'match_start': 'DATE', 'match_end': 'DATE'});
CREATE OR REPLACE TABLE bowler_matches AS
SELECT * FROM read_csv('{data}/bowler_matches.csv', types = {'match_id': 'VARCHAR', 'bowler_id': 'VARCHAR', 'date': 'DATE'});
CREATE OR REPLACE TABLE bowler_innings AS
SELECT * FROM read_csv('{data}/bowler_innings.csv', types = {'match_id': 'VARCHAR', 'bowler_id': 'VARCHAR', 'date': 'DATE'});
CREATE OR REPLACE TABLE test_spells AS
SELECT * FROM read_csv('{data}/test_spells.csv', types = {'match_id': 'VARCHAR', 'bowler_id': 'VARCHAR', 'date': 'DATE'});
CREATE OR REPLACE TABLE week1_peaks AS
SELECT * FROM read_csv('{data}/bowler_year_peaks.csv', types = {'bowler_id': 'VARCHAR', 'peak_window_end': 'DATE'});
