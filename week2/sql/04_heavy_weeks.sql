-- Measure 2: heavy weeks. One row per regular bowler per year, using that year's busiest 7 days.
CREATE OR REPLACE VIEW bowler_years AS
WITH long_match_years AS (   -- "regular" = 5 or more Test or multi-day matches in the year
    SELECT bowler_id, year(first_day) AS year, count(*) AS long_matches
    FROM (SELECT bowler_id, match_id, min(date) AS first_day
          FROM bowler_days WHERE match_type IN ('Test', 'MDM') GROUP BY ALL)
    GROUP BY ALL HAVING count(*) >= 5
), peaks AS (                -- busiest window; the earliest one wins a tie
    SELECT bowler_id, year(date) AS year, date AS peak_window_end, balls_7d AS peak_7day_balls
    FROM seven_day_balls
    QUALIFY row_number() OVER (PARTITION BY bowler_id, year(date) ORDER BY balls_7d DESC, date) = 1
)
SELECT p.bowler_id, b.name, b.country, p.year, l.long_matches, p.peak_window_end, p.peak_7day_balls,
       date_diff('day', b.birth_date, p.peak_window_end) / 365.25 AS age,
       p.peak_7day_balls >= 234 AS heavy,
       p.peak_7day_balls >= 294 AS very_heavy
FROM peaks p JOIN long_match_years l USING (bowler_id, year) JOIN bowlers b USING (bowler_id);

CREATE OR REPLACE VIEW heavy_summary AS
SELECT count(*) AS bowler_years, count(DISTINCT bowler_id) AS bowlers,
       round(100 * avg(heavy::INT), 1) AS pct_heavy, round(100 * avg(very_heavy::INT), 1) AS pct_very_heavy
FROM bowler_years;
