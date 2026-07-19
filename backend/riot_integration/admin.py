from django.contrib import admin
from .models import RiotAccount, RankSnapshot, MatchSnapshot


@admin.register(RiotAccount)
class RiotAccountAdmin(admin.ModelAdmin):
    list_display = ("game_name", "tag_line", "owner", "region", "platform", "last_updated")
    search_fields = ("game_name", "tag_line", "puuid", "owner__username")
    list_filter = ("region", "platform")


@admin.register(RankSnapshot)
class RankSnapshotAdmin(admin.ModelAdmin):
    list_display = ("account", "queue_type", "tier", "rank", "league_points", "wins", "losses", "created_at")
    list_filter = ("queue_type", "tier")
    search_fields = ("account__game_name", "account__tag_line")


@admin.register(MatchSnapshot)
class MatchSnapshotAdmin(admin.ModelAdmin):
    list_display = ("account", "champion_name", "win", "kills", "deaths", "assists", "game_creation")
    list_filter = ("win", "champion_name")
    search_fields = ("account__game_name", "account__tag_line", "match_id")
    # raw_data is huge, so keep it out of the list view and only show it on the detail page
    readonly_fields = ("raw_data",)