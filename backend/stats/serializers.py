from rest_framework import serializers

from riot_integration.models import RiotAccount, RankSnapshot, MatchSnapshot


class RankSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = RankSnapshot
        fields = ("queue_type", "tier", "rank", "league_points", "wins", "losses", "created_at")


class MatchSnapshotSerializer(serializers.ModelSerializer):
    class Meta:
        model = MatchSnapshot
        fields = (
            "match_id", "queue_id", "game_creation", "game_duration",
            "champion_name", "kills", "deaths", "assists", "win", "items",
        )


class ComparisonAccountSerializer(serializers.ModelSerializer):
    """
    One side of a comparison - an account plus its most recent rank per
    queue and its most recent matches.
    """

    ranks = serializers.SerializerMethodField()
    recent_matches = serializers.SerializerMethodField()
    win_rate = serializers.SerializerMethodField()

    class Meta:
        model = RiotAccount
        fields = ("puuid", "game_name", "tag_line", "region", "platform", "ranks", "recent_matches", "win_rate")

    def get_ranks(self, account):
        # Only the LATEST snapshot per queue_type, not the full history -
        # comparisons care about "where are you now", not the whole timeline.
        latest_by_queue = {}
        for snapshot in account.rank_snapshots.all():  # already ordered -created_at
            if snapshot.queue_type not in latest_by_queue:
                latest_by_queue[snapshot.queue_type] = snapshot
        return RankSnapshotSerializer(latest_by_queue.values(), many=True).data

    def get_recent_matches(self, account):
        matches = account.match_snapshots.all()[:10]  # already ordered -game_creation
        return MatchSnapshotSerializer(matches, many=True).data

    def get_win_rate(self, account):
        matches = account.match_snapshots.all()[:20]
        if not matches:
            return None
        wins = sum(1 for m in matches if m.win)
        return round((wins / len(matches)) * 100, 1)