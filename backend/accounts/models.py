from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import Q


class User(AbstractUser):
    """
    Custom user model, extending Django's built-in AbstractUser.
    """

    display_name = models.CharField(max_length=50, blank=True)
    bio = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.display_name or self.username


class Friendship(models.Model):
    """
    A directional friend request/relationship between two users.
    Status tracks the lifecycle: pending -> accepted/rejected.

    "Are these two users friends" = a Friendship row exists between them
    (in either direction) with status='accepted'.
    """

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
    ]

    from_user = models.ForeignKey(
        User, related_name="friend_requests_sent", on_delete=models.CASCADE
    )
    to_user = models.ForeignKey(
        User, related_name="friend_requests_received", on_delete=models.CASCADE
    )
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            # Prevents the exact same (from_user, to_user) pair being requested twice.
            # Does NOT stop the reverse pair (B->A) if A->B already exists - that
            # case is checked in the view/serializer instead, since it requires
            # an OR query Django can't express as a single DB constraint.
            models.UniqueConstraint(
                fields=["from_user", "to_user"], name="unique_friend_request_pair"
            ),
            models.CheckConstraint(
                condition=~Q(from_user=models.F("to_user")),
                name="cannot_friend_self",
            ),
        ]

    def __str__(self):
        return f"{self.from_user} -> {self.to_user} ({self.status})"