import apiClient from './client';

export function syncRiotAccount({ gameName, tagLine, region, platform, matchCount = 20 }) {
  return apiClient
    .post('/riot/sync/', {
      game_name: gameName,
      tag_line: tagLine,
      region,
      platform,
      match_count: matchCount,
    })
    .then((res) => res.data);
}

/**
 * Live, read-only lookup for ANY player - no auth relationship required
 * beyond being logged in, nothing cached. This is the op.gg-style
 * "search any summoner" call.
 */
export function searchPlayer({ gameName, tagLine, region, platform, matchCount = 10 }) {
  return apiClient
    .get('/riot/search/', {
      params: {
        game_name: gameName,
        tag_line: tagLine,
        region,
        platform,
        match_count: matchCount,
      },
    })
    .then((res) => res.data);
}

export function getAccount(region, gameName, tagLine) {
  return apiClient.get(`/riot/account/${region}/${gameName}/${tagLine}/`).then((res) => res.data);
}

export function getLeagueEntries(platform, puuid) {
  return apiClient.get(`/riot/league/${platform}/${puuid}/`).then((res) => res.data);
}

export function getMatchIds(region, puuid) {
  return apiClient.get(`/riot/matches/${region}/${puuid}/`).then((res) => res.data);
}

export function getMatchDetail(region, matchId) {
  return apiClient.get(`/riot/match/${region}/${matchId}/`).then((res) => res.data);
}