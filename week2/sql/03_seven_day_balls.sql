-- Measure 1: match balls on this day plus the previous 6 days.
CREATE OR REPLACE VIEW seven_day_balls AS
WITH daily AS (              -- one row per bowler per date, across all formats
    SELECT bowler_id, date, sum(balls) AS balls
    FROM bowler_days GROUP BY bowler_id, date
)
SELECT bowler_id, date, balls,
       sum(balls) OVER (
           PARTITION BY bowler_id ORDER BY date
           RANGE BETWEEN INTERVAL 6 DAYS PRECEDING AND CURRENT ROW
       ) AS balls_7d
FROM daily;
