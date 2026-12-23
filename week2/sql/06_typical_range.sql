-- Measure 4: typical range = 10th to 90th percentile, so about 8 in 10 innings fall inside it.
CREATE OR REPLACE VIEW range_all_bowlers AS
SELECT match_type, bowling_innings, count(*) AS innings,
       round(min(overs), 1) AS lowest, round(quantile_cont(overs, 0.1), 1) AS typical_low,
       round(median(overs), 1) AS median, round(quantile_cont(overs, 0.9), 1) AS typical_high, round(max(overs), 1) AS highest
FROM innings_overs GROUP BY ALL ORDER BY match_type DESC, bowling_innings;

CREATE OR REPLACE VIEW range_by_innings_length AS
SELECT match_type, bowling_innings, innings_length, count(*) AS innings,
       round(quantile_cont(overs, 0.1), 1) AS typical_low, round(median(overs), 1) AS median,
       round(quantile_cont(overs, 0.9), 1) AS typical_high
FROM innings_overs GROUP BY ALL
ORDER BY match_type DESC, bowling_innings, min(opposition_overs);   -- short, normal, long

-- A bowler's own range needs 10 innings in both; otherwise use the figures for all bowlers and say so.
CREATE OR REPLACE VIEW range_per_bowler AS
WITH own AS (
    SELECT bowler_id, name, match_type, bowling_innings, count(*) AS innings,
           quantile_cont(overs, 0.1) AS low, median(overs) AS mid, quantile_cont(overs, 0.9) AS high
    FROM innings_overs GROUP BY ALL
), enough AS (
    SELECT bowler_id, match_type, count(*) = 2 AND min(innings) >= 10 AS own_range FROM own GROUP BY ALL
), pairs AS (                -- give every bowler a row for both innings, even if one is missing
    SELECT DISTINCT o.bowler_id, o.name, o.match_type, n.bowling_innings FROM own o CROSS JOIN (VALUES (1), (2)) n(bowling_innings)
)
SELECT p.bowler_id, p.name, p.match_type, p.bowling_innings, coalesce(o.innings, 0) AS innings,
       round(CASE WHEN e.own_range THEN o.low ELSE a.typical_low END, 1) AS typical_low,
       round(CASE WHEN e.own_range THEN o.mid ELSE a.median END, 1) AS median,
       round(CASE WHEN e.own_range THEN o.high ELSE a.typical_high END, 1) AS typical_high,
       CASE WHEN e.own_range THEN 'own record' ELSE 'all bowlers' END AS based_on
FROM pairs p JOIN enough e USING (bowler_id, match_type)
LEFT JOIN own o USING (bowler_id, match_type, bowling_innings)
JOIN range_all_bowlers a USING (match_type, bowling_innings)
ORDER BY match_type DESC, name, p.bowler_id, bowling_innings;
