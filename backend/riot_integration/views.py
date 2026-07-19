from django.conf import settings
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status, permissions

from .client import RiotAPIClient
from .exceptions import (
    SummonerNotFoundError,
    InvalidAPIKeyError,
    RateLimitExceededError,
    RiotAPIError,
)
from .services import full_sync, live_player_lookup


@api_view(["GET"])
def get_account_view(request, region, game_name, tag_line):
    """
    GET /api/riot/account/<region>/<game_name>/<tag_line>/

    region: 'americas' | 'europe' | 'asia' | 'sea'
    Returns: { puuid, gameName, tagLine }
    """
    client = RiotAPIClient(api_key=settings.RIOT_API_KEY)

    try:
        account = client.get_account_by_riot_id(
            game_name=game_name,
            tag_line=tag_line,
            region=region,
        )
        return Response(account, status=status.HTTP_200_OK)

    except SummonerNotFoundError:
        return Response(
            {"error": "No account found with that Riot ID."},
            status=status.HTTP_404_NOT_FOUND,
        )

    except InvalidAPIKeyError:
        return Response(
            {"error": "Riot API key is invalid or expired."},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    except RateLimitExceededError as e:
        return Response(
            {"error": "Rate limited by Riot API.", "retry_after": e.retry_after},
            status=status.HTTP_429_TOO_MANY_REQUESTS,
        )

    except RiotAPIError as e:
        return Response(
            {"error": "Unexpected error from Riot API.", "detail": str(e)},
            status=status.HTTP_502_BAD_GATEWAY,
        )


@api_view(["GET"])
def get_match_ids_view(request, region, puuid):
    """
    GET /api/riot/matches/<region>/<puuid>/

    region: 'americas' | 'europe' | 'asia' | 'sea'
    Returns: a list of match IDs for the given summoner.
    """
    client = RiotAPIClient(api_key=settings.RIOT_API_KEY)

    try:
        match_ids = client.get_match_ids(puuid=puuid, region=region)
        return Response(match_ids, status=status.HTTP_200_OK)

    except SummonerNotFoundError:
        return Response(
            {"error": "No matches found for that summoner."},
            status=status.HTTP_404_NOT_FOUND,
        )

    except InvalidAPIKeyError:
        return Response(
            {"error": "Riot API key is invalid or expired."},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    except RateLimitExceededError as e:
        return Response(
            {"error": "Rate limited by Riot API.", "retry_after": e.retry_after},
            status=status.HTTP_429_TOO_MANY_REQUESTS,
        )

    except RiotAPIError as e:
        return Response(
            {"error": "Unexpected error from Riot API.", "detail": str(e)},
            status=status.HTTP_502_BAD_GATEWAY,
        )


@api_view(["GET"])
def get_match_detail_view(request, region, match_id):
    """
    GET /api/riot/match/<region>/<match_id>/

    region: 'americas' | 'europe' | 'asia' | 'sea'
    Returns: detailed match information for the given match ID.
    """
    client = RiotAPIClient(api_key=settings.RIOT_API_KEY)

    try:
        match_detail = client.get_match_detail(match_id=match_id, region=region)
        return Response(match_detail, status=status.HTTP_200_OK)

    except SummonerNotFoundError:
        return Response(
            {"error": "No match found with that ID."},
            status=status.HTTP_404_NOT_FOUND,
        )

    except InvalidAPIKeyError:
        return Response(
            {"error": "Riot API key is invalid or expired."},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    except RateLimitExceededError as e:
        return Response(
            {"error": "Rate limited by Riot API.", "retry_after": e.retry_after},
            status=status.HTTP_429_TOO_MANY_REQUESTS,
        )

    except RiotAPIError as e:
        return Response(
            {"error": "Unexpected error from Riot API.", "detail": str(e)},
            status=status.HTTP_502_BAD_GATEWAY,
        )


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def sync_account_view(request):
    """
    POST /api/riot/sync/
    Requires auth (Authorization: Bearer <access_token>).
    Body: { "game_name": str, "tag_line": str, "region": str, "platform": str, "match_count": int (optional) }

    Runs the full sync pipeline (account -> ranks -> matches) and persists
    the results to the database. If this RiotAccount has no owner yet, the
    currently authenticated user is set as its owner - this is how a user
    "links" a League account to their platform account. Syncing an account
    someone else already owns does NOT reassign it to you.
    """
    game_name = request.data.get("game_name")
    tag_line = request.data.get("tag_line")
    region = request.data.get("region")
    platform = request.data.get("platform")
    match_count = request.data.get("match_count", 20)

    missing = [
        field for field, value in
        [("game_name", game_name), ("tag_line", tag_line), ("region", region), ("platform", platform)]
        if not value
    ]
    if missing:
        return Response(
            {"error": f"Missing required fields: {', '.join(missing)}"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        result = full_sync(
            game_name=game_name,
            tag_line=tag_line,
            region=region,
            platform=platform,
            match_count=match_count,
            owner=request.user,
        )
        return Response(
            {
                "puuid": result["account"].puuid,
                "game_name": result["account"].game_name,
                "tag_line": result["account"].tag_line,
                "owner": result["account"].owner.username if result["account"].owner else None,
                "ranks_synced": result["ranks_synced"],
                "matches_synced": result["matches_synced"],
            },
            status=status.HTTP_200_OK,
        )

    except SummonerNotFoundError:
        return Response(
            {"error": "No account found with that Riot ID."},
            status=status.HTTP_404_NOT_FOUND,
        )

    except InvalidAPIKeyError:
        return Response(
            {"error": "Riot API key is invalid or expired."},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    except RateLimitExceededError as e:
        return Response(
            {"error": "Rate limited by Riot API.", "retry_after": e.retry_after},
            status=status.HTTP_429_TOO_MANY_REQUESTS,
        )

    except RiotAPIError as e:
        return Response(
            {"error": "Unexpected error from Riot API.", "detail": str(e)},
            status=status.HTTP_502_BAD_GATEWAY,
        )


@api_view(["GET"])
def get_league_entries_view(request, platform, puuid):
    """
    GET /api/riot/league/<platform>/<puuid>/

    platform: 'na1' | 'euw1' | 'eun1' | 'kr' | etc.
    Returns: a list of league entry dicts (solo/duo, flex, etc.)
    """
    client = RiotAPIClient(api_key=settings.RIOT_API_KEY)

    try:
        entries = client.get_league_entries(puuid=puuid, platform=platform)
        return Response(entries, status=status.HTTP_200_OK)

    except SummonerNotFoundError:
        return Response(
            {"error": "No ranked entries found for that summoner."},
            status=status.HTTP_404_NOT_FOUND,
        )

    except InvalidAPIKeyError:
        return Response(
            {"error": "Riot API key is invalid or expired."},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    except RateLimitExceededError as e:
        return Response(
            {"error": "Rate limited by Riot API.", "retry_after": e.retry_after},
            status=status.HTTP_429_TOO_MANY_REQUESTS,
        )

    except RiotAPIError as e:
        return Response(
            {"error": "Unexpected error from Riot API.", "detail": str(e)},
            status=status.HTTP_502_BAD_GATEWAY,
        )


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def player_search_view(request):
    """
    GET /api/riot/search/?game_name=X&tag_line=Y&region=europe&platform=euw1&match_count=10

    Live, read-only lookup for ANY player - no ownership or friendship
    check, nothing saved to the database. This is the op.gg-style
    "search any summoner" endpoint, distinct from /riot/sync/ (which
    caches and claims ownership) and /stats/compare/ (which is
    friendship-gated).
    """
    game_name = request.query_params.get("game_name")
    tag_line = request.query_params.get("tag_line")
    region = request.query_params.get("region")
    platform = request.query_params.get("platform")
    match_count = int(request.query_params.get("match_count", 10))

    missing = [
        field for field, value in
        [("game_name", game_name), ("tag_line", tag_line), ("region", region), ("platform", platform)]
        if not value
    ]
    if missing:
        return Response(
            {"error": f"Missing required query parameters: {', '.join(missing)}"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        result = live_player_lookup(
            game_name=game_name,
            tag_line=tag_line,
            region=region,
            platform=platform,
            match_count=match_count,
        )
        return Response(result, status=status.HTTP_200_OK)

    except SummonerNotFoundError:
        return Response(
            {"error": "No player found with that Riot ID in that region."},
            status=status.HTTP_404_NOT_FOUND,
        )

    except InvalidAPIKeyError:
        return Response(
            {"error": "Riot API key is invalid or expired."},
            status=status.HTTP_502_BAD_GATEWAY,
        )

    except RateLimitExceededError as e:
        return Response(
            {"error": "Rate limited by Riot API.", "retry_after": e.retry_after},
            status=status.HTTP_429_TOO_MANY_REQUESTS,
        )

    except RiotAPIError as e:
        return Response(
            {"error": "Unexpected error from Riot API.", "detail": str(e)},
            status=status.HTTP_502_BAD_GATEWAY,
        )