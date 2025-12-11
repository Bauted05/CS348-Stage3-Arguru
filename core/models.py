from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class Team(models.Model):
    name = models.CharField(max_length=80, unique=True)
    short_name = models.CharField(max_length=12, blank=True)
    founded = models.PositiveIntegerField(null=True, blank=True)

    def __str__(self):
        return self.name


class Player(models.Model):
    GK, DF, MF, FW = "GK", "DF", "MF", "FW"
    POSITION_CHOICES = [
        (GK, "Goalkeeper"),
        (DF, "Defender"),
        (MF, "Midfielder"),
        (FW, "Forward"),
    ]

    name = models.CharField(max_length=80)
    nationality = models.CharField(max_length=40, blank=True)
    position = models.CharField(max_length=2, choices=POSITION_CHOICES)
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="players")

    def __str__(self):
        return f"{self.name} ({self.get_position_display()})"


class Match(models.Model):
    date = models.DateField()
    time = models.TimeField()
    venue = models.CharField(max_length=80, blank=True)

    team_home = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="home_matches")
    team_away = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="away_matches")

    score_home = models.PositiveIntegerField(default=0)
    score_away = models.PositiveIntegerField(default=0)
    is_final = models.BooleanField(default=False)

    class Meta:
        indexes = [
            models.Index(fields=["date", "time"]),
            models.Index(fields=["team_home"]),
            models.Index(fields=["team_away"]),
        ]

    def clean(self):
        if self.team_home_id and self.team_away_id and self.team_home_id == self.team_away_id:
            raise ValidationError("Home and away teams must be different.")

    def __str__(self):
        return f"{self.date} {self.time} — {self.team_home} vs {self.team_away}"


class Goal(models.Model):
    match = models.ForeignKey(Match, on_delete=models.CASCADE, related_name="goals")
    minute = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(120)])
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="goals")
    scoring_team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="goals_scored")

    class Meta:
        indexes = [
            models.Index(fields=["match"]),
            models.Index(fields=["player"]),
            models.Index(fields=["scoring_team"]),
        ]

    def __str__(self):
        return f"{self.match} — {self.player} {self.minute}'"
