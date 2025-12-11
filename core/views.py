from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.urls import reverse
from django.db.models.deletion import ProtectedError
from django.http import JsonResponse  # added
from .models import Team, Player, Match, Goal
from .forms import MatchForm, GoalForm, ReportFilterForm, TeamForm, PlayerForm
from .reporting import fetch_report_orm, fetch_summary_sql
from .utils import recompute_match_score


def home(request):
    return render(request, "core/home.html")

def team_list(request):
    teams = Team.objects.order_by("name")
    return render(request, "core/team_list.html", {"teams": teams})

def team_create(request):
    if request.method == "POST":
        form = TeamForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Team created.")
            return redirect("core:team_list")
    else:
        form = TeamForm()
    return render(request, "core/team_form.html", {"form": form, "title": "New Team"})

def team_edit(request, pk):
    team = get_object_or_404(Team, pk=pk)
    if request.method == "POST":
        form = TeamForm(request.POST, instance=team)
        if form.is_valid():
            form.save()
            messages.success(request, "Team updated.")
            return redirect("core:team_list")
    else:
        form = TeamForm(instance=team)
    return render(request, "core/team_form.html", {"form": form, "title": "Edit Team"})

def team_delete(request, pk):
    team = get_object_or_404(Team, pk=pk)
    if request.method == "POST":
        try:
            team.delete()
            messages.success(request, "Team and all related matches/goals/players deleted.")
        except ProtectedError:
            messages.error(request, "Cannot delete: team is referenced by protected records.")
        return redirect("core:team_list")
    # Pre-delete impact summary
    matches_count = team.home_matches.count() + team.away_matches.count()
    goals_count = team.goals_scored.count() + Goal.objects.filter(player__team=team).count()
    players_count = team.players.count()
    return render(request, "core/confirm_delete.html", {
        "object": team,
        "type": "Team",
        "impact": {"matches": matches_count, "goals": goals_count, "players": players_count},
    })

def player_list(request):
    players = Player.objects.select_related("team").order_by("team__name", "name")
    return render(request, "core/player_list.html", {"players": players})

def player_create(request):
    if request.method == "POST":
        form = PlayerForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Player created.")
            return redirect("core:player_list")
    else:
        form = PlayerForm()
    return render(request, "core/player_form.html", {"form": form, "title": "New Player"})

def player_edit(request, pk):
    player = get_object_or_404(Player, pk=pk)
    if request.method == "POST":
        form = PlayerForm(request.POST, instance=player)
        if form.is_valid():
            form.save()
            messages.success(request, "Player updated.")
            return redirect("core:player_list")
    else:
        form = PlayerForm(instance=player)
    return render(request, "core/player_form.html", {"form": form, "title": "Edit Player"})

def player_delete(request, pk):
    player = get_object_or_404(Player, pk=pk)
    if request.method == "POST":
        player.delete()
        messages.success(request, "Player deleted.")
        return redirect("core:player_list")
    return render(request, "core/confirm_delete.html", {"object": player, "type": "Player"})

def match_list(request):
    matches = Match.objects.all().order_by("date", "time")
    return render(request, "core/match_list.html", {"matches": matches})

def match_create(request):
    if request.method == "POST":
        form = MatchForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            m = Match(
                date=cd["date"],
                time=cd["time"],
                venue=cd.get("venue", ""),
                team_home=cd["team_home"],
                team_away=cd["team_away"],
            )
            # run model-level validation (clean) before save
            m.full_clean()
            m.save()
            messages.success(request, "Match created.")
            return redirect(reverse("core:match_detail", args=[m.pk]))
    else:
        form = MatchForm()
    return render(request, "core/match_form.html", {"form": form, "title": "New Match"})

def match_detail(request, pk):
    match = get_object_or_404(Match, pk=pk)
    goals = match.goals.select_related("player", "scoring_team").order_by("minute")
    return render(request, "core/match_detail.html", {"match": match, "goals": goals})

def match_edit(request, pk):
    match = get_object_or_404(Match, pk=pk)
    if request.method == "POST":
        form = MatchForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            match.date = cd["date"]
            match.time = cd["time"]
            match.venue = cd.get("venue", "")
            match.team_home = cd["team_home"]
            match.team_away = cd["team_away"]
            match.full_clean()
            match.save()
            messages.success(request, "Match updated.")
            return redirect(reverse("core:match_detail", args=[match.pk]))
    else:
        form = MatchForm(initial={
            "date": match.date,
            "time": match.time,
            "venue": match.venue,
            "team_home": match.team_home_id,
            "team_away": match.team_away_id,
        })
    return render(request, "core/match_form.html", {"form": form, "title": "Edit Match"})

def match_delete(request, pk):
    match = get_object_or_404(Match, pk=pk)
    if request.method == "POST":
        match.delete()
        messages.success(request, "Match deleted.")
        return redirect(reverse("core:match_list"))
    return render(request, "core/confirm_delete.html", {"object": match, "type": "Match"})

def goal_create(request, match_id):
    match = get_object_or_404(Match, pk=match_id)
    if request.method == "POST":
        form = GoalForm(request.POST, match=match)
        if form.is_valid():
            cd = form.cleaned_data
            goal = Goal(
                match=match,
                minute=cd["minute"],
                player=cd["player"],
                scoring_team=cd["scoring_team"],
            )
            goal.full_clean()
            goal.save()
            recompute_match_score(match)
            messages.success(request, "Goal added and score updated.")
            return redirect(reverse("core:match_detail", args=[match.pk]))
    else:
        form = GoalForm(match=match)
    return render(request, "core/goal_form.html", {"form": form, "match": match})

# New API endpoint to fetch all players belonging to either team in a match
# Response schema: {"players": [{"id": int, "name": str, "team_id": int, "team_name": str}, ...]}
# Only supports GET.

def match_players_api(request, pk):
    match = get_object_or_404(Match, pk=pk)
    qs = Player.objects.filter(team_id__in=[match.team_home_id, match.team_away_id]).select_related("team").order_by("team__name", "name")
    players = [
        {
            "id": p.id,
            "name": p.name,
            "team_id": p.team_id,
            "team_name": p.team.name,
        }
        for p in qs
    ]
    return JsonResponse({"players": players})

def report_view(request):
    # Stub for now; we will implement filters/queries later
    form = ReportFilterForm(request.GET or None)
    matches = []
    summary = {"matches_count": 0, "total_goals": 0, "avg_goals_per_match": None}

    if form.is_valid():
        start_date = form.cleaned_data.get("start_date")
        end_date = form.cleaned_data.get("end_date")
        team = form.cleaned_data.get("team")
        team_id = team.id if team else None

        matches = fetch_report_orm(start_date, end_date, team_id)
        summary = fetch_summary_sql(start_date, end_date, team_id)

    context = {"form": form, "matches": matches, "summary": summary}
    return render(request, "core/report.html", context)
