from django.contrib.auth.password_validation import validate_password
from django.db.models import Q
from rest_framework import serializers

from .models import User, Friendship


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("username", "email", "password", "password_confirm", "display_name")

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")
        user = User.objects.create_user(password=password, **validated_data)
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "display_name", "bio", "created_at")
        read_only_fields = fields


class UpdateProfileSerializer(serializers.ModelSerializer):
    """
    Separate from UserSerializer on purpose - UserSerializer is entirely
    read-only (used for displaying profiles everywhere), while this one
    intentionally exposes only the two fields a user is allowed to
    self-edit. username/email are deliberately excluded here; changing
    those would need extra handling (uniqueness checks, email
    verification) that's out of scope for now.
    """

    class Meta:
        model = User
        fields = ("display_name", "bio")

    def validate_display_name(self, value):
        return value.strip()

    def validate_bio(self, value):
        return value.strip()


class FriendshipSerializer(serializers.ModelSerializer):
    """
    Used for listing requests/friendships. Nests the other user's public
    info so the frontend doesn't need a second lookup per row.
    """

    from_user = UserSerializer(read_only=True)
    to_user = UserSerializer(read_only=True)

    class Meta:
        model = Friendship
        fields = ("id", "from_user", "to_user", "status", "created_at")
        read_only_fields = fields


class SendFriendRequestSerializer(serializers.Serializer):
    """
    Input-only serializer for creating a friend request.
    Not a ModelSerializer because the actual creation logic (checking for
    an existing relationship in either direction, setting from_user from
    the request) needs to happen in the view, not automatically.
    """

    to_user_id = serializers.IntegerField()

    def validate_to_user_id(self, value):
        if not User.objects.filter(id=value).exists():
            raise serializers.ValidationError("No user with that ID exists.")
        return value

    def validate(self, attrs):
        request = self.context["request"]
        to_user_id = attrs["to_user_id"]

        if request.user.id == to_user_id:
            raise serializers.ValidationError("You cannot send a friend request to yourself.")

        # Check for an existing relationship in EITHER direction
        existing = Friendship.objects.filter(
            Q(from_user=request.user, to_user_id=to_user_id)
            | Q(from_user_id=to_user_id, to_user=request.user)
        ).first()

        if existing:
            raise serializers.ValidationError(
                f"A friendship request already exists between these users (status: {existing.status})."
            )

        return attrs