from django.db import connection
from django.db.models import Count, Q
from .models import Match


def fetch_report_orm(start_date=None, end_date=None, team_id=None):
    qs = Match.objects.select_related("team_home", "team_away").order_by("date", "time")
    if start_date:
        qs = qs.filter(date__gte=start_date)
    if end_date:
        qs = qs.filter(date__lte=end_date)
    if team_id:
        qs = qs.filter(Q(team_home_id=team_id) | Q(team_away_id=team_id))
    qs = qs.annotate(goal_count=Count("goals"))
    return qs


def fetch_summary_sql(start_date=None, end_date=None, team_id=None):
    params = []
    where = []
    if start_date:
        where.append("m.date >= %s")
        params.append(start_date)
    if end_date:
        where.append("m.date <= %s")
        params.append(end_date)
    if team_id:
        where.append("(m.team_home_id = %s OR m.team_away_id = %s)")
        params.extend([team_id, team_id])
    where_sql = (" WHERE " + " AND ".join(where)) if where else ""
    # MySQL-compatible AVG with divide-by-zero guard
    sql = f"""
        SELECT
            COUNT(DISTINCT m.id) AS matches_count,
            COALESCE(SUM(g_cnt.cnt), 0) AS total_goals,
            CASE
                WHEN COUNT(DISTINCT m.id) = 0 THEN NULL
                ELSE ROUND(COALESCE(SUM(g_cnt.cnt), 0) / NULLIF(COUNT(DISTINCT m.id), 0), 2)
            END AS avg_goals_per_match
        FROM core_match m
        LEFT JOIN (
            SELECT match_id, COUNT(*) AS cnt
            FROM core_goal
            GROUP BY match_id
        ) AS g_cnt ON g_cnt.match_id = m.id
        {where_sql};
    """
    with connection.cursor() as cur:
        cur.execute(sql, params)
        row = cur.fetchone()
    return {
        "matches_count": row[0],
        "total_goals": row[1],
        "avg_goals_per_match": float(row[2]) if row[2] is not None else None,
    }
