-- Compare the SQL with the week 1 tables, which were calculated separately in Python.
CREATE OR REPLACE VIEW confirm AS
SELECT 'Bowler-years' AS item, (SELECT count(*) FROM bowler_years)::VARCHAR AS sql_result, '1748' AS expected
UNION ALL SELECT 'Share at 234+ balls (%)', (SELECT pct_heavy FROM heavy_summary)::VARCHAR, '74.9'
UNION ALL SELECT 'Peaks that differ from Python',
    (SELECT count(*) FROM bowler_years y FULL JOIN week1_peaks w USING (bowler_id, year)
     WHERE y.peak_7day_balls IS DISTINCT FROM w.peak_7day_balls OR y.peak_window_end IS DISTINCT FROM w.peak_window_end)::VARCHAR, '0'
UNION ALL SELECT 'Test first innings, median overs', (SELECT median::DECIMAL(4,1) FROM range_all_bowlers WHERE match_type = 'Test' AND bowling_innings = 1)::VARCHAR, '19.0'
UNION ALL SELECT 'Test second innings, median overs', (SELECT median::DECIMAL(4,1) FROM range_all_bowlers WHERE match_type = 'Test' AND bowling_innings = 2)::VARCHAR, '13.0'
UNION ALL SELECT 'Test bowlers with their own range', (SELECT count(DISTINCT bowler_id) FROM range_per_bowler WHERE match_type = 'Test' AND based_on = 'own record')::VARCHAR, '114';
