from django.db.models import Count
from django.db import connection
from .models import Match


def recompute_match_score(match: Match):
    """
    Recalculate match.score_home and match.score_away from Goal rows.
    """
    agg = (
        match.goals.values("scoring_team")
        .annotate(c=Count("id"))
    )
    home = 0
    away = 0
    for row in agg:
        if row["scoring_team"] == match.team_home_id:
            home = row["c"]
        elif row["scoring_team"] == match.team_away_id:
            away = row["c"]
    # only update the two fields
    match.score_home = home
    match.score_away = away
    match.save(update_fields=["score_home", "score_away"])


def finalize_match(match_id: int):
    """
    Stored procedure simulation for SQLite.
    Counts the number of goals scored by home and away teams,
    updates the Match table's score_home and score_away fields,
    and sets is_final = TRUE for that match.

    This function executes raw SQL to simulate a stored procedure.
    """
    with connection.cursor() as cursor:
        # Execute the finalize_match logic using raw SQL
        cursor.execute("""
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
            WHERE id = %s;
        """, [match_id])

        return cursor.rowcount > 0


def finalize_match_raw_sql(match_id: int):
    """
    Alternative: Execute pure SQL statement that can be used directly.
    Returns the SQL string for documentation purposes.
    """
    sql = f"""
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
    WHERE id = {match_id};
    """
    return sql
