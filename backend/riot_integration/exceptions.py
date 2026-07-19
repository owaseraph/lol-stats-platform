class RiotAPIError(Exception):
    """Base exception for all Riot API errors."""
    def __init__(self, message="An error occurred while calling the Riot API", status_code=None):
        self.status_code = status_code
        super().__init__(message)


class SummonerNotFoundError(RiotAPIError):
    """Raised on 404 - summoner/account/match not found."""
    def __init__(self, message="The requested resource was not found"):
        super().__init__(message, status_code=404)


class InvalidAPIKeyError(RiotAPIError):
    """Raised on 401/403 - bad, missing, or expired API key."""
    def __init__(self, message="Riot API key is invalid, missing, or expired", status_code=403):
        super().__init__(message, status_code=status_code)


class RateLimitExceededError(RiotAPIError):
    """Raised on 429 - too many requests sent to the Riot API."""
    def __init__(self, retry_after=None):
        self.retry_after = retry_after
        message = f"Rate limit exceeded. Retry after: {retry_after} seconds" if retry_after else "Rate limit exceeded"
        super().__init__(message, status_code=429)