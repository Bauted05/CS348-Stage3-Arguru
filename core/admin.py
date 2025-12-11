from django.contrib import admin
from .models import Team, Player, Match, Goal

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("name", "short_name", "founded")
    search_fields = ("name", "short_name")

@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ("name", "position", "team", "nationality")
    list_filter = ("position", "team")
    search_fields = ("name", "nationality")

class GoalInline(admin.TabularInline):
    model = Goal
    fields = ("minute", "player", "scoring_team")
    extra = 1

@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ("date", "time", "team_home", "team_away", "score_home", "score_away", "is_final")
    list_filter = ("is_final", "team_home", "team_away", "date")
    search_fields = ("venue",)
    inlines = [GoalInline]

@admin.register(Goal)
class GoalAdmin(admin.ModelAdmin):
    list_display = ("match", "minute", "player", "scoring_team")
    list_filter = ("scoring_team", "match")
    search_fields = ("player__name",)
