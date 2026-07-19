import requests

from .exceptions import (
    RiotAPIError,
    SummonerNotFoundError,
    InvalidAPIKeyError,
    RateLimitExceededError,
)


class RiotAPIClient:
    """
    Thin wrapper around Riot's League of Legends API.

    This class is the ONLY place in the project that should know about
    Riot's URLs, headers, and status codes. Everything else (views,
    services, tasks) should call methods on this class and work with
    plain Python dicts/lists in return.
    """

    def __init__(self, api_key: str):
        if not api_key:
            raise ValueError("RiotAPIClient requires a non-empty api_key")

        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({"X-Riot-Token": self.api_key})

    # ------------------------------------------------------------------
    # Internal helper - every public method funnels through this
    # ------------------------------------------------------------------
    def _get(self, url: str, params: dict = None) -> dict:
        response = self.session.get(url, params=params, timeout=10)

        if response.status_code == 200:
            return response.json()

        if response.status_code == 404:
            raise SummonerNotFoundError()

        if response.status_code in (401, 403):
            raise InvalidAPIKeyError(status_code=response.status_code)

        if response.status_code == 429:
            retry_after = response.headers.get("Retry-After")
            raise RateLimitExceededError(retry_after=retry_after)

        # Anything else (500s, unexpected codes) - raise a generic error
        # with as much context as we can for debugging.
        raise RiotAPIError(
            message=f"Unexpected Riot API response: {response.status_code} - {response.text[:200]}",
            status_code=response.status_code,
        )

    # ------------------------------------------------------------------
    # Account endpoints (regional routing: americas / europe / asia)
    # ------------------------------------------------------------------
    def get_account_by_riot_id(self, game_name: str, tag_line: str, region: str) -> dict:
        """
        region: 'americas' | 'europe' | 'asia' | 'sea'
        Returns dict with keys: puuid, gameName, tagLine
        """
        url = f"https://{region}.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{game_name}/{tag_line}"
        return self._get(url)

    # ------------------------------------------------------------------
    # League / ranked endpoints (platform routing: na1 / euw1 / etc.)
    # ------------------------------------------------------------------
    def get_league_entries(self, puuid: str, platform: str) -> list:
        """
        platform: 'na1' | 'euw1' | 'eun1' | 'kr' | etc.
        Returns a list of league entry dicts (solo/duo, flex, etc.)
        """
        url = f"https://{platform}.api.riotgames.com/lol/league/v4/entries/by-puuid/{puuid}"
        return self._get(url)

    # ------------------------------------------------------------------
    # Match endpoints (regional routing: americas / europe / asia)
    # ------------------------------------------------------------------
    def get_match_ids(self, puuid: str, region: str, count: int = 20, start: int = 0) -> list:
        """
        region: 'americas' | 'europe' | 'asia' | 'sea'
        Returns a list of match ID strings.
        """
        url = f"https://{region}.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids"
        params = {"start": start, "count": count}
        return self._get(url, params=params)

    def get_match_detail(self, match_id: str, region: str) -> dict:
        """
        region: 'americas' | 'europe' | 'asia' | 'sea'
        Returns the full match detail JSON.
        """
        url = f"https://{region}.api.riotgames.com/lol/match/v5/matches/{match_id}"
        return self._get(url)