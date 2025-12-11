import pytest
from django.urls import reverse
from core.models import Team, Match, Goal, Player


@pytest.mark.django_db
def test_team_delete_cascades(client):
    """Test that deleting a team cascades to matches, goals, and players."""
    t1 = Team.objects.create(name="A")
    t2 = Team.objects.create(name="B")
    p1 = Player.objects.create(name="Striker", position="FW", team=t1)
    m = Match.objects.create(date="2025-11-01", time="12:00", team_home=t1, team_away=t2)
    Goal.objects.create(match=m, minute=10, player=p1, scoring_team=t1)

    # Verify objects exist before deletion
    assert Team.objects.filter(pk=t1.pk).exists()
    assert Match.objects.filter(pk=m.pk).exists()
    assert Goal.objects.count() == 1
    assert Player.objects.filter(pk=p1.pk).exists()

    # Delete team t1
    t1.delete()

    # Verify cascade deletion worked
    assert not Team.objects.filter(pk=t1.pk).exists(), "Team should be deleted"
    assert not Match.objects.filter(pk=m.pk).exists(), "Match should be cascade deleted"
    assert not Goal.objects.exists(), "Goal should be cascade deleted"
    assert not Player.objects.filter(pk=p1.pk).exists(), "Player should be cascade deleted"

    # Team 2 should still exist
    assert Team.objects.filter(pk=t2.pk).exists(), "Team B should still exist"


@pytest.mark.django_db
def test_team_delete_view_shows_impact(client):
    """Test that the team delete view shows impact summary."""
    t1 = Team.objects.create(name="Impact Test")
    t2 = Team.objects.create(name="Other")
    p1 = Player.objects.create(name="Player1", position="FW", team=t1)
    p2 = Player.objects.create(name="Player2", position="GK", team=t1)
    m1 = Match.objects.create(date="2025-11-01", time="12:00", team_home=t1, team_away=t2)
    m2 = Match.objects.create(date="2025-11-02", time="14:00", team_home=t2, team_away=t1)
    Goal.objects.create(match=m1, minute=10, player=p1, scoring_team=t1)
    Goal.objects.create(match=m1, minute=45, player=p2, scoring_team=t1)

    # GET the team delete confirmation page
    response = client.get(reverse("core:team_delete", args=[t1.pk]))

    assert response.status_code == 200
    assert "Impact Test" in response.content.decode()
    assert "2 match(es)" in response.content.decode()
    assert "2 goal(s)" in response.content.decode()
    assert "2 player(s)" in response.content.decode()

