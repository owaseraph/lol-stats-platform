from django.urls import path
from . import views

app_name = "riot_integration"

urlpatterns = [
    path(
        "account/<str:region>/<str:game_name>/<str:tag_line>/",
        views.get_account_view,
        name="get_account",
    ),
    path(
        "league/<str:platform>/<str:puuid>/",
        views.get_league_entries_view,
        name="get_league_entries",
    ),
    path(
        "matches/<str:region>/<str:puuid>/",
        views.get_match_ids_view,
        name="get_match_ids",
    ),
    path(
        "match/<str:region>/<str:match_id>/",
        views.get_match_detail_view,
        name="get_match_detail",
    ),
    path(
        "sync/",
        views.sync_account_view,
        name="sync_account",
    ),
    path(
        "search/",
        views.player_search_view,
        name="player_search",
    ),
]