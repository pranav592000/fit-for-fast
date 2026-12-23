-- Measure 3: overs bowled in each bowling innings (legal balls / 6, so 19.5 means 19 overs and 3 balls).
CREATE OR REPLACE VIEW innings_overs AS
SELECT i.match_id, i.date, i.match_type, i.bowler_id, b.name, i.bowling_innings,
       i.legal_balls / 6.0 AS overs,
       i.innings_legal_balls / 6.0 AS opposition_overs,
       CASE WHEN i.innings_legal_balls <= 80 * 6 THEN 'short'
            WHEN i.innings_legal_balls <= 120 * 6 THEN 'normal' ELSE 'long' END AS innings_length
FROM bowler_innings i JOIN bowlers b USING (bowler_id);
