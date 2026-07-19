import apiClient from './client';

export function sendFriendRequest(toUserId) {
  return apiClient
    .post('/accounts/friends/request/', { to_user_id: toUserId })
    .then((res) => res.data);
}

export function acceptFriendRequest(friendshipId) {
  return apiClient
    .post(`/accounts/friends/${friendshipId}/accept/`)
    .then((res) => res.data);
}

export function rejectFriendRequest(friendshipId) {
  return apiClient
    .post(`/accounts/friends/${friendshipId}/reject/`)
    .then((res) => res.data);
}

export function getFriends() {
  return apiClient.get('/accounts/friends/').then((res) => res.data);
}

export function getPendingRequests() {
  return apiClient.get('/accounts/friends/requests/').then((res) => res.data);
}