import apiClient from './client';

/**
 * Compares the current user's linked Riot account against another user's.
 * Backend enforces that the target must be the current user or an
 * accepted friend - a 403 here means "not friends", a 404 means either
 * the user doesn't exist or has no linked Riot account.
 */
export function compareStats(userId) {
  return apiClient.get(`/stats/compare/${userId}/`).then((res) => res.data);
}