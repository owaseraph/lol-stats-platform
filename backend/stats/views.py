from django.contrib.auth import get_user_model
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .serializers import ComparisonAccountSerializer
from .services import get_comparison, ComparisonNotAllowedError, NoLinkedAccountError

User = get_user_model()


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def compare_stats_view(request, user_id):
    """
    GET /api/stats/compare/<user_id>/

    Compares the current user's linked Riot account against the target
    user's linked Riot account. Only allowed if the target is the current
    user themselves or an accepted friend - this is enforced in the
    service layer, not here, so the rule lives in one place.
    """
    try:
        target_user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({"error": "No user with that ID exists."}, status=status.HTTP_404_NOT_FOUND)

    try:
        my_account, their_account = get_comparison(request.user, target_user)
    except ComparisonNotAllowedError as e:
        return Response({"error": str(e)}, status=status.HTTP_403_FORBIDDEN)
    except NoLinkedAccountError as e:
        return Response({"error": str(e)}, status=status.HTTP_404_NOT_FOUND)

    return Response(
        {
            "me": ComparisonAccountSerializer(my_account).data,
            "them": ComparisonAccountSerializer(their_account).data,
        },
        status=status.HTTP_200_OK,
    )