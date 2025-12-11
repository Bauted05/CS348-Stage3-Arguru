from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from .models import Team, Player


class MatchForm(forms.Form):
    date = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    time = forms.TimeField(widget=forms.TimeInput(attrs={"type": "time"}))
    venue = forms.CharField(max_length=80, required=False)
    team_home = forms.ModelChoiceField(queryset=Team.objects.all(), label="Home")
    team_away = forms.ModelChoiceField(queryset=Team.objects.all(), label="Away")

    def clean(self):
        cleaned = super().clean()
        th = cleaned.get("team_home")
        ta = cleaned.get("team_away")
        if th and ta and th == ta:
            raise ValidationError("Home and away teams must be different.")
        return cleaned


class GoalForm(forms.Form):
    minute = forms.IntegerField(min_value=1, max_value=120, help_text="1–120")
    scoring_team = forms.ModelChoiceField(queryset=Team.objects.none())
    player = forms.ModelChoiceField(queryset=Player.objects.none())

    def __init__(self, *args, **kwargs):
        self.match = kwargs.pop("match", None)
        super().__init__(*args, **kwargs)

        # scoring team limited to the two teams in this match
        if self.match:
            self.fields["scoring_team"].queryset = Team.objects.filter(
                id__in=[self.match.team_home_id, self.match.team_away_id]
            )

        # When bound, pick up the selected scoring team to filter players
        selected_team_id = None
        if self.is_bound:
            selected_team_id = self.data.get(self.add_prefix("scoring_team"))
        else:
            # if there's initial data (e.g., when re-rendering), respect it
            initial_team = self.initial.get("scoring_team")
            if initial_team:
                selected_team_id = getattr(initial_team, "id", initial_team)

        if selected_team_id:
            try:
                selected_team_id = int(selected_team_id)
                self.fields["player"].queryset = Player.objects.filter(team_id=selected_team_id).order_by("name")
            except (ValueError, TypeError):
                self.fields["player"].queryset = Player.objects.none()
        else:
            # No team chosen yet -> keep players empty and let validation enforce selection order
            self.fields["player"].queryset = Player.objects.none()

    def clean(self):
        cleaned = super().clean()
        st = cleaned.get("scoring_team")
        pl = cleaned.get("player")
        if st and pl and pl.team_id != st.id:
            raise ValidationError("Selected player must belong to the scoring team.")
        return cleaned


class ReportFilterForm(forms.Form):
    start_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    end_date = forms.DateField(required=False, widget=forms.DateInput(attrs={"type": "date"}))
    team = forms.ModelChoiceField(queryset=Team.objects.all(), required=False, empty_label="All teams")


class TeamForm(forms.ModelForm):
    class Meta:
        model = Team
        fields = ["name", "short_name", "founded"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "short_name": forms.TextInput(attrs={"class": "form-control"}),
            "founded": forms.NumberInput(attrs={"class": "form-control", "min": 1800}),
        }


class PlayerForm(forms.ModelForm):
    class Meta:
        model = Player
        fields = ["name", "nationality", "position", "team"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "nationality": forms.TextInput(attrs={"class": "form-control"}),
            "position": forms.Select(attrs={"class": "form-select"}),
            "team": forms.Select(attrs={"class": "form-select"}),
        }
