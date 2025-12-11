from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Goal
from .utils import recompute_match_score


@receiver(post_save, sender=Goal)
def goal_saved(sender, instance, **kwargs):
    """Recompute match score after a goal is saved."""
    recompute_match_score(instance.match)


@receiver(post_delete, sender=Goal)
def goal_deleted(sender, instance, **kwargs):
    """Recompute match score after a goal is deleted."""
    recompute_match_score(instance.match)

