from datetime import datetime, timezone as dt_timezone

from django.conf import settings

from .client import RiotAPIClient
from .models import RiotAccount, RankSnapshot, MatchSnapshot


def _get_client() -> RiotAPIClient:
    return RiotAPIClient(api_key=settings.RIOT_API_KEY)


def live_player_lookup(game_name: str, tag_line: str, region: str, platform: str, match_count: int = 10) -> dict:
    """
    Fetches a player's account, ranks, and recent matches directly from
    Riot's live API and returns them in a plain dict - NOTHING is saved
    to the database, and there's no ownership/friendship check, since
    this is for looking up ANY player (op.gg-style search), not just
    accounts linked to platform users.

    Shaped to match ComparisonAccountSerializer's output so the frontend
    can reuse the same RankCard/MatchRow components as the dashboard and
    compare pages.
    """
    client = _get_client()

    account_data = client.get_account_by_riot_id(game_name=game_name, tag_line=tag_line, region=region)
    puuid = account_data["puuid"]

    league_entries = client.get_league_entries(puuid=puuid, platform=platform)
    ranks = [
        {
            "queue_type": entry["queueType"],
            "tier": entry["tier"],
            "rank": entry["rank"],
            "league_points": entry["leaguePoints"],
            "wins": entry["wins"],
            "losses": entry["losses"],
        }
        for entry in league_entries
    ]

    match_ids = client.get_match_ids(puuid=puuid, region=region, count=match_count)

    recent_matches = []
    wins = 0
    for match_id in match_ids:
        match_data = client.get_match_detail(match_id=match_id, region=region)
        participant = _find_participant(match_data, puuid)
        if participant is None:
            continue

        if participant["win"]:
            wins += 1

        recent_matches.append(
            {
                "match_id": match_id,
                "queue_id": match_data["info"]["queueId"],
                "game_duration": match_data["info"]["gameDuration"],
                "champion_name": participant["championName"],
                "kills": participant["kills"],
                "deaths": participant["deaths"],
                "assists": participant["assists"],
                "win": participant["win"],
                "items": [participant.get(f"item{i}", 0) for i in range(7)],
            }
        )

    win_rate = round((wins / len(recent_matches)) * 100, 1) if recent_matches else None

    return {
        "puuid": puuid,
        "game_name": account_data["gameName"],
        "tag_line": account_data["tagLine"],
        "region": region,
        "platform": platform,
        "ranks": ranks,
        "recent_matches": recent_matches,
        "win_rate": win_rate,
    }


def sync_riot_account(game_name: str, tag_line: str, region: str, platform: str, owner=None) -> RiotAccount:
    """
    Fetches the account from Riot and creates/updates the local RiotAccount row.

    owner: optional Django User. If provided and the account has no owner
    yet, this user is set as the owner (i.e. "claims" the account). An
    already-owned account is never silently reassigned - that has to be
    a deliberate separate action, not a side effect of a stats refresh.
    """
    client = _get_client()
    account_data = client.get_account_by_riot_id(
        game_name=game_name, tag_line=tag_line, region=region
    )

    account, _created = RiotAccount.objects.update_or_create(
        puuid=account_data["puuid"],
        defaults={
            "game_name": account_data["gameName"],
            "tag_line": account_data["tagLine"],
            "region": region,
            "platform": platform,
        },
    )

    if owner is not None and account.owner_id is None:
        account.owner = owner
        account.save(update_fields=["owner"])

    return account


def sync_rank_snapshots(account: RiotAccount) -> list[RankSnapshot]:
    """
    Fetches current league entries and inserts a NEW RankSnapshot row per
    queue type. Does not overwrite old snapshots - that history is kept
    on purpose so rank progression can be tracked over time.
    """
    client = _get_client()
    entries = client.get_league_entries(puuid=account.puuid, platform=account.platform)

    created_snapshots = []
    for entry in entries:
        snapshot = RankSnapshot.objects.create(
            account=account,
            queue_type=entry["queueType"],
            tier=entry["tier"],
            rank=entry["rank"],
            league_points=entry["leaguePoints"],
            wins=entry["wins"],
            losses=entry["losses"],
        )
        created_snapshots.append(snapshot)

    return created_snapshots


def _find_participant(match_data: dict, puuid: str) -> dict | None:
    """
    Match detail JSON contains all 10 participants. This finds the one
    that matches our account's puuid, so we only store our own stats.
    """
    for participant in match_data["info"]["participants"]:
        if participant["puuid"] == puuid:
            return participant
    return None


def sync_match_snapshots(account: RiotAccount, count: int = 20) -> list[MatchSnapshot]:
    """
    Fetches recent match IDs, skips ones already cached for this account,
    and saves a MatchSnapshot row for each new one - storing only this
    account's participant data, plus the full participant blob as raw_data.
    """
    client = _get_client()
    match_ids = client.get_match_ids(puuid=account.puuid, region=account.region, count=count)

    already_cached = set(
        MatchSnapshot.objects.filter(account=account, match_id__in=match_ids)
        .values_list("match_id", flat=True)
    )

    new_snapshots = []
    for match_id in match_ids:
        if match_id in already_cached:
            continue

        match_data = client.get_match_detail(match_id=match_id, region=account.region)
        participant = _find_participant(match_data, account.puuid)

        if participant is None:
            # Shouldn't normally happen, but don't blow up the whole sync
            # if one match's data is unexpectedly missing this puuid.
            continue

        game_creation_ms = match_data["info"]["gameCreation"]
        game_creation_dt = datetime.fromtimestamp(game_creation_ms / 1000, tz=dt_timezone.utc)

        snapshot = MatchSnapshot.objects.create(
            account=account,
            match_id=match_id,
            queue_id=match_data["info"]["queueId"],
            game_creation=game_creation_dt,
            game_duration=match_data["info"]["gameDuration"],
            champion_name=participant["championName"],
            kills=participant["kills"],
            deaths=participant["deaths"],
            assists=participant["assists"],
            win=participant["win"],
            items=[
                participant.get(f"item{i}", 0) for i in range(7)
            ],
            raw_data=participant,
        )
        new_snapshots.append(snapshot)

    return new_snapshots


def full_sync(game_name: str, tag_line: str, region: str, platform: str, match_count: int = 20, owner=None) -> dict:
    """
    Convenience function that runs the full pipeline: account -> ranks -> matches.
    Returns a small summary dict, useful for API responses or logging.
    """
    account = sync_riot_account(game_name, tag_line, region, platform, owner=owner)
    rank_snapshots = sync_rank_snapshots(account)
    match_snapshots = sync_match_snapshots(account, count=match_count)

    return {
        "account": account,
        "ranks_synced": len(rank_snapshots),
        "matches_synced": len(match_snapshots),
    }