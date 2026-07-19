from django.db.models import Q
from rest_framework import status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import User, Friendship
from .serializers import (
    RegisterSerializer,
    UserSerializer,
    UpdateProfileSerializer,
    FriendshipSerializer,
    SendFriendRequestSerializer,
)


# ----------------------------------------------------------------------
# Auth
# ----------------------------------------------------------------------
@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "PATCH"])
@permission_classes([permissions.IsAuthenticated])
def me_view(request):
    """
    GET /api/accounts/me/  -> returns the current user's profile
    PATCH /api/accounts/me/ -> partial update of display_name and/or bio
    """
    if request.method == "GET":
        return Response(UserSerializer(request.user).data, status=status.HTTP_200_OK)

    serializer = UpdateProfileSerializer(request.user, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(UserSerializer(request.user).data, status=status.HTTP_200_OK)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def search_users_view(request):
    """
    GET /api/accounts/search/?username=<query>

    Case-insensitive partial match on username, excludes the requesting
    user themselves (you can't friend yourself), capped at 10 results so
    a broad query like "a" doesn't return the entire user table.
    """
    query = request.query_params.get("username", "").strip()

    if not query:
        return Response(
            {"error": "A 'username' query parameter is required."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    users = (
        User.objects.filter(username__icontains=query)
        .exclude(id=request.user.id)
        .order_by("username")[:10]
    )

    return Response(UserSerializer(users, many=True).data, status=status.HTTP_200_OK)


# ----------------------------------------------------------------------
# Friends
# ----------------------------------------------------------------------
@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def send_friend_request_view(request):
    """
    POST /api/accounts/friends/request/
    Body: { "to_user_id": int }

    Creates a pending Friendship from the current user to the target user.
    """
    serializer = SendFriendRequestSerializer(data=request.data, context={"request": request})
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    friendship = Friendship.objects.create(
        from_user=request.user,
        to_user_id=serializer.validated_data["to_user_id"],
        status="pending",
    )
    return Response(FriendshipSerializer(friendship).data, status=status.HTTP_201_CREATED)


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def accept_friend_request_view(request, friendship_id):
    """
    POST /api/accounts/friends/<friendship_id>/accept/

    Only the RECEIVER (to_user) of a pending request can accept it.
    """
    try:
        friendship = Friendship.objects.get(id=friendship_id, to_user=request.user, status="pending")
    except Friendship.DoesNotExist:
        return Response(
            {"error": "No pending friend request found with that ID for you."},
            status=status.HTTP_404_NOT_FOUND,
        )

    friendship.status = "accepted"
    friendship.save()
    return Response(FriendshipSerializer(friendship).data, status=status.HTTP_200_OK)


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def reject_friend_request_view(request, friendship_id):
    """
    POST /api/accounts/friends/<friendship_id>/reject/

    Only the RECEIVER (to_user) of a pending request can reject it.
    """
    try:
        friendship = Friendship.objects.get(id=friendship_id, to_user=request.user, status="pending")
    except Friendship.DoesNotExist:
        return Response(
            {"error": "No pending friend request found with that ID for you."},
            status=status.HTTP_404_NOT_FOUND,
        )

    friendship.status = "rejected"
    friendship.save()
    return Response(FriendshipSerializer(friendship).data, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def list_friends_view(request):
    """
    GET /api/accounts/friends/

    Returns all ACCEPTED friendships involving the current user,
    regardless of who sent the original request.
    """
    friendships = Friendship.objects.filter(
        Q(from_user=request.user) | Q(to_user=request.user),
        status="accepted",
    )
    return Response(FriendshipSerializer(friendships, many=True).data, status=status.HTTP_200_OK)


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def list_pending_requests_view(request):
    """
    GET /api/accounts/friends/requests/

    Returns pending requests sent TO the current user (i.e. awaiting
    their response) - not ones they've sent out themselves.
    """
    friendships = Friendship.objects.filter(to_user=request.user, status="pending")
    return Response(FriendshipSerializer(friendships, many=True).data, status=status.HTTP_200_OK)