from django.db.models import Q

from accounts.models import Friendship
from riot_integration.models import RiotAccount


class ComparisonNotAllowedError(Exception):
    """Raised when the requesting user isn't allowed to compare with the target user."""
    pass


class NoLinkedAccountError(Exception):
    """Raised when a user has no linked RiotAccount to compare."""
    pass


def are_friends(user_a, user_b) -> bool:
    return Friendship.objects.filter(
        Q(from_user=user_a, to_user=user_b) | Q(from_user=user_b, to_user=user_a),
        status="accepted",
    ).exists()


def get_comparison(requesting_user, target_user):
    """
    Returns (requesting_user_account, target_user_account) if the comparison
    is allowed. Comparisons are allowed between yourself and:
      - yourself (comparing your own linked accounts isn't useful here, but
        not explicitly forbidden either)
      - a user you are friends with (status='accepted')

    Raises ComparisonNotAllowedError or NoLinkedAccountError otherwise.
    """
    if requesting_user.id != target_user.id and not are_friends(requesting_user, target_user):
        raise ComparisonNotAllowedError(
            "You can only compare stats with yourself or an accepted friend."
        )

    requesting_account = RiotAccount.objects.filter(owner=requesting_user).first()
    target_account = RiotAccount.objects.filter(owner=target_user).first()

    if requesting_account is None:
        raise NoLinkedAccountError("You have no linked Riot account. Sync one first.")
    if target_account is None:
        raise NoLinkedAccountError(f"{target_user.username} has no linked Riot account.")

    return requesting_account, target_account