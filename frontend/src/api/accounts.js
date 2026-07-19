import apiClient from './client';

export function searchUsers(username) {
  return apiClient
    .get('/accounts/search/', { params: { username } })
    .then((res) => res.data);
}