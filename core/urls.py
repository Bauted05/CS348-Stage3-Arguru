from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("teams/", views.team_list, name="team_list"),
    path("teams/new/", views.team_create, name="team_create"),
    path("teams/<int:pk>/edit/", views.team_edit, name="team_edit"),
    path("teams/<int:pk>/delete/", views.team_delete, name="team_delete"),
    path("players/", views.player_list, name="player_list"),
    path("players/new/", views.player_create, name="player_create"),
    path("players/<int:pk>/edit/", views.player_edit, name="player_edit"),
    path("players/<int:pk>/delete/", views.player_delete, name="player_delete"),
    path("matches/", views.match_list, name="match_list"),
    path("matches/new/", views.match_create, name="match_create"),
    path("matches/<int:pk>/", views.match_detail, name="match_detail"),
    path("matches/<int:pk>/edit/", views.match_edit, name="match_edit"),
    path("matches/<int:pk>/delete/", views.match_delete, name="match_delete"),
    path("goals/new/<int:match_id>/", views.goal_create, name="goal_create"),
    path("api/match/<int:pk>/players/", views.match_players_api, name="match_players_api"),  # new API endpoint
    path("report/", views.report_view, name="report"),
]
