from django.conf import settings
from django.db import models


class RiotAccount(models.Model):
    """
    A linked League of Legends account. This is the anchor point for all
    cached data - ranks and matches both point back to this.
    """

    REGION_CHOICES = [
        ("americas", "Americas"),
        ("europe", "Europe"),
        ("asia", "Asia"),
        ("sea", "SEA"),
    ]

    PLATFORM_CHOICES = [
        ("na1", "North America"),
        ("euw1", "EU West"),
        ("eun1", "EU Nordic & East"),
        ("kr", "Korea"),
        ("jp1", "Japan"),
        ("br1", "Brazil"),
        ("la1", "LAN"),
        ("la2", "LAS"),
        ("oc1", "Oceania"),
        ("tr1", "Turkey"),
        ("ru", "Russia"),
    ]

    puuid = models.CharField(max_length=100, unique=True, primary_key=True)
    game_name = models.CharField(max_length=100)
    tag_line = models.CharField(max_length=10)

    region = models.CharField(max_length=20, choices=REGION_CHOICES)
    platform = models.CharField(max_length=10, choices=PLATFORM_CHOICES)

    # Nullable/blank on purpose - a RiotAccount can exist without being
    # claimed by any platform user (e.g. someone looked up a stranger's
    # stats). A user can also have more than one linked account, hence
    # this being a ForeignKey (many accounts -> one owner) rather than
    # a OneToOneField.
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="riot_accounts",
    )

    last_updated = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["game_name", "tag_line"]),
        ]

    def __str__(self):
        return f"{self.game_name}#{self.tag_line}"


class RankSnapshot(models.Model):
    """
    A point-in-time record of a RiotAccount's rank in a given queue.
    Deliberately NOT updated in place - a new row is inserted on every
    refresh, so rank history/progression can be graphed later.
    """

    QUEUE_CHOICES = [
        ("RANKED_SOLO_5x5", "Ranked Solo/Duo"),
        ("RANKED_FLEX_SR", "Ranked Flex"),
    ]

    account = models.ForeignKey(
        RiotAccount, on_delete=models.CASCADE, related_name="rank_snapshots"
    )

    queue_type = models.CharField(max_length=30, choices=QUEUE_CHOICES)
    tier = models.CharField(max_length=20)          # e.g. "PLATINUM"
    rank = models.CharField(max_length=5)            # e.g. "III"
    league_points = models.PositiveIntegerField()

    wins = models.PositiveIntegerField()
    losses = models.PositiveIntegerField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["account", "queue_type", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.account} - {self.queue_type}: {self.tier} {self.rank} ({self.league_points} LP)"


class MatchSnapshot(models.Model):
    """
    One row per (match, account) pair - i.e. this account's performance
    in this specific match. raw_data keeps the full participant blob from
    Riot so nothing is lost even if we didn't model every field.
    """

    account = models.ForeignKey(
        RiotAccount, on_delete=models.CASCADE, related_name="match_snapshots"
    )

    match_id = models.CharField(max_length=50)
    queue_id = models.PositiveIntegerField()

    game_creation = models.DateTimeField()   # when the match started
    game_duration = models.PositiveIntegerField()  # seconds

    champion_name = models.CharField(max_length=50)
    kills = models.PositiveIntegerField()
    deaths = models.PositiveIntegerField()
    assists = models.PositiveIntegerField()
    win = models.BooleanField()

    items = models.JSONField(default=list)      # list of item IDs
    raw_data = models.JSONField()                # full participant blob from Riot

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-game_creation"]
        constraints = [
            models.UniqueConstraint(
                fields=["account", "match_id"], name="unique_account_match"
            )
        ]
        indexes = [
            models.Index(fields=["account", "-game_creation"]),
        ]

    def __str__(self):
        result = "Win" if self.win else "Loss"
        return f"{self.account} - {self.champion_name} ({result}) - {self.match_id}"