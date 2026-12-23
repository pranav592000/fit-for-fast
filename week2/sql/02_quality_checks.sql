-- One row per check. "problems" must be 0 for a check to pass; "info" rows are known gaps to report.
CREATE OR REPLACE VIEW quality_checks AS
SELECT 'Duplicate bowlers' AS check_name, 'must be 0' AS rule, count(*) - count(DISTINCT bowler_id) AS problems FROM bowlers
UNION ALL
SELECT 'Duplicate bowler-days', 'must be 0', count(*) - count(DISTINCT (match_id, date, bowler_id)) FROM bowler_days
UNION ALL
SELECT 'Duplicate bowler-innings', 'must be 0', count(*) - count(DISTINCT (match_id, bowling_innings, bowler_id)) FROM bowler_innings
UNION ALL
SELECT 'Duplicate spells', 'must be 0', count(*) - count(DISTINCT (match_id, match_innings, bowler_id, spell)) FROM test_spells
UNION ALL
SELECT 'Bowling days with no matching bowler', 'must be 0', count(*) FROM bowler_days d ANTI JOIN bowlers b USING (bowler_id)
UNION ALL
SELECT 'Days outside their match dates', 'must be 0', count(*) FROM bowler_days WHERE date NOT BETWEEN match_start AND match_end
UNION ALL
SELECT 'Matches where innings balls do not add up', 'must be 0', count(*)
FROM bowler_matches m
LEFT JOIN (SELECT match_id, bowler_id, sum(balls) AS balls FROM bowler_innings GROUP BY ALL) i USING (match_id, bowler_id)
WHERE m.balls IS DISTINCT FROM i.balls
UNION ALL
SELECT 'Bowlers with no birth date', 'info', count(*) FROM bowlers WHERE birth_date IS NULL
UNION ALL
SELECT 'Names shared by two or more bowlers', 'info', count(*) FROM (SELECT name FROM bowlers GROUP BY name HAVING count(*) > 1);

-- Matches on file per year and competition group. Sudden changes here can look like changes in workload.
CREATE OR REPLACE VIEW coverage AS
SELECT year(date) AS year,
       count(DISTINCT match_id) FILTER (match_type = 'Test') AS tests,
       count(DISTINCT match_id) FILTER (event LIKE '%County Championship%') AS county_championship,
       count(DISTINCT match_id) FILTER (event LIKE '%Sheffield Shield%') AS sheffield_shield,
       count(DISTINCT match_id) FILTER (event LIKE '%Plunket Shield%') AS plunket_shield,
       count(DISTINCT match_id) AS all_long_matches
FROM bowler_matches GROUP BY 1 ORDER BY 1;
