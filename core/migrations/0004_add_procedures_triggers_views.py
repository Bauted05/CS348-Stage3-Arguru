# Generated migration for stored procedures, triggers, and views
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0003_alter_goal_player'),
    ]

    operations = [
        # Step 1: Create stored procedure finalize_match
        # SQLite doesn't support stored procedures natively, but we can simulate it
        # by creating a trigger-based approach or using a Python function.
        # For pure SQL, we'll document the procedure and provide a way to call it.

        # Step 2: Create triggers to auto-update match score on goal insert/delete
        migrations.RunSQL(
            sql="""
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
            """,
            reverse_sql="DROP TRIGGER IF EXISTS update_match_score_on_insert;"
        ),

        migrations.RunSQL(
            sql="""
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
            """,
            reverse_sql="DROP TRIGGER IF EXISTS update_match_score_on_delete;"
        ),

        # Step 3: Create view for top scorers
        migrations.RunSQL(
            sql="""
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
            """,
            reverse_sql="DROP VIEW IF EXISTS TopScorers;"
        ),

        # Step 4: Create view for match summaries
        migrations.RunSQL(
            sql="""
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
            """,
            reverse_sql="DROP VIEW IF EXISTS MatchSummary;"
        ),
    ]

