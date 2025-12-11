-- ============================================================================
-- Stage 3: SQL Stored Procedures, Triggers, and Views for SQLite
-- ============================================================================
-- This file contains all SQL statements that are executed via Django migrations.
-- These can also be executed manually in SQLite if needed.
-- ============================================================================

-- ============================================================================
-- STEP 1: Stored Procedure - finalize_match
-- ============================================================================
-- Note: SQLite does not support true stored procedures. This SQL statement
-- simulates the behavior of a stored procedure and should be executed
-- with a specific match_id parameter.
--
-- In Django, use: from core.utils import finalize_match
--                 finalize_match(match_id)
--
-- Raw SQL (replace ? with match_id):
-- ----------------------------------------------------------------------------

-- FINALIZE_MATCH PROCEDURE SIMULATION
-- Counts goals by home/away teams, updates scores, and sets is_final = TRUE
UPDATE core_match
SET
    score_home = (
        SELECT COUNT(*)
        FROM core_goal g
        WHERE g.match_id = core_match.id
        AND g.scoring_team_id = core_match.team_home_id
    ),
    score_away = (
        SELECT COUNT(*)
        FROM core_goal g
        WHERE g.match_id = core_match.id
        AND g.scoring_team_id = core_match.team_away_id
    ),
    is_final = 1
WHERE id = ?;  -- Replace ? with the actual match_id


-- ============================================================================
-- STEP 2: Triggers - Auto-update match scores
-- ============================================================================
-- These triggers automatically recalculate score_home and score_away
-- whenever a goal is inserted or deleted.
-- ----------------------------------------------------------------------------

-- Trigger for INSERT on Goal table
CREATE TRIGGER IF NOT EXISTS update_match_score_on_insert
AFTER INSERT ON core_goal
BEGIN
    UPDATE core_match
    SET score_home = (
        SELECT COUNT(*)
        FROM core_goal g
        WHERE g.match_id = NEW.match_id
        AND g.scoring_team_id = core_match.team_home_id
    ),
    score_away = (
        SELECT COUNT(*)
        FROM core_goal g
        WHERE g.match_id = NEW.match_id
        AND g.scoring_team_id = core_match.team_away_id
    )
    WHERE id = NEW.match_id;
END;

-- Trigger for DELETE on Goal table
CREATE TRIGGER IF NOT EXISTS update_match_score_on_delete
AFTER DELETE ON core_goal
BEGIN
    UPDATE core_match
    SET score_home = (
        SELECT COUNT(*)
        FROM core_goal g
        WHERE g.match_id = OLD.match_id
        AND g.scoring_team_id = core_match.team_home_id
    ),
    score_away = (
        SELECT COUNT(*)
        FROM core_goal g
        WHERE g.match_id = OLD.match_id
        AND g.scoring_team_id = core_match.team_away_id
    )
    WHERE id = OLD.match_id;
END;


-- ============================================================================
-- STEP 3: View - TopScorers
-- ============================================================================
-- Shows player name, team name, and total number of goals
-- Results sorted by total goals descending
-- ----------------------------------------------------------------------------

CREATE VIEW IF NOT EXISTS TopScorers AS
SELECT
    p.id AS player_id,
    p.name AS player_name,
    t.name AS team_name,
    COUNT(g.id) AS total_goals
FROM core_player p
JOIN core_team t ON p.team_id = t.id
LEFT JOIN core_goal g ON g.player_id = p.id
GROUP BY p.id, p.name, t.name
HAVING COUNT(g.id) > 0
ORDER BY total_goals DESC;


-- ============================================================================
-- STEP 4: View - MatchSummary
-- ============================================================================
-- Shows match details with team names and total goals
-- Used for the report page
-- ----------------------------------------------------------------------------

CREATE VIEW IF NOT EXISTS MatchSummary AS
SELECT
    m.id AS match_id,
    m.date AS match_date,
    m.time AS match_time,
    m.venue AS venue,
    th.name AS team_home_name,
    ta.name AS team_away_name,
    m.score_home,
    m.score_away,
    (m.score_home + m.score_away) AS total_goals,
    m.is_final
FROM core_match m
JOIN core_team th ON m.team_home_id = th.id
JOIN core_team ta ON m.team_away_id = ta.id;


-- ============================================================================
-- CLEANUP / DROP STATEMENTS (for reverting)
-- ============================================================================

-- DROP TRIGGER IF EXISTS update_match_score_on_insert;
-- DROP TRIGGER IF EXISTS update_match_score_on_delete;
-- DROP VIEW IF EXISTS TopScorers;
-- DROP VIEW IF EXISTS MatchSummary;

